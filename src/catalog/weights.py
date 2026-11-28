"""Net product weights from the read-only catalog; independent of price availability."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from .homologation import MAPPINGS, description_matches
from .sql_prices import PriceSourceUnavailable, SqlPriceProvider

WEIGHT_KEYS = ('tp50', 'tp37', 'column_linear', 'column_cross', 'beam')
WEIGHT_NAMES = ('Bloque TP50', 'Bloque TP37', 'Columna C · lineal', 'Columna E · esquina/cruz', 'Vigabloque')


class SqlWeightProvider(SqlPriceProvider):
    def fetch(self, skus, *, refresh=False):
        skus = sorted(set(skus))
        allowed = {MAPPINGS[key][0] for key in WEIGHT_KEYS}
        if not skus or not set(skus).issubset(allowed):
            raise PriceSourceUnavailable('Consulta de pesos no permitida.')
        schema = settings.THREER_SQL_SCHEMA
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', schema):
            raise PriceSourceUnavailable('Configuración del catálogo no válida.')
        if not settings.THREER_SQL_HOST or not settings.THREER_SQL_PASSWORD:
            raise PriceSourceUnavailable('Conexión de pesos pendiente de configurar.')
        key = '3r-weights-v1:' + '|'.join((settings.THREER_SQL_HOST, settings.THREER_SQL_DATABASE, schema, ','.join(skus)))
        if not refresh:
            previous = cache.get(key)
            if previous is not None:
                return previous
        connection = None
        try:
            connection = self._connect()
            with connection.cursor(as_dict=True) as cursor:
                self._check_readonly(cursor)
                placeholders = ','.join(['%s'] * len(skus))
                cursor.execute(f"""SELECT ARTICULO AS sku, DESCRIPCION AS description,
                    ACTIVO AS active, UNIDAD_VENTA AS sale_unit,
                    UNIDAD_ALMACEN AS storage_unit, PESO_NETO AS unit_weight_kg
                    FROM [{schema}].[ARTICULO] WHERE ARTICULO IN ({placeholders})""", tuple(skus))
                rows = cursor.fetchmany(len(skus) + 1)
                if len(rows) > len(skus):
                    raise PriceSourceUnavailable('Artículos de peso duplicados; revisar el catálogo.')
            result = {}
            for sku in skus:
                matches = [row for row in rows if row['sku'] == sku]
                if len(matches) != 1:
                    result[sku] = {'status': 'pending', 'reason': 'Artículo sin peso único disponible.'}
                    continue
                row = matches[0]
                try:
                    weight = Decimal(str(row.get('unit_weight_kg')))
                except InvalidOperation:
                    weight = Decimal('NaN')
                if row['active'] != 'S':
                    reason = 'Artículo inactivo.'
                elif any((row.get(key) or '').strip().upper() != 'UND' for key in ('sale_unit', 'storage_unit')):
                    reason = 'Unidad comercial distinta de pieza; falta conversión del peso.'
                elif not weight.is_finite() or weight <= 0:
                    reason = 'Peso neto del artículo sin completar o inválido.'
                else:
                    result[sku] = {**row, 'unit_weight_kg': weight, 'status': 'ready'}
                    continue
                result[sku] = {'status': 'pending', 'reason': reason}
            response = {'articles': result, 'fetched_at': timezone.now().isoformat()}
            cache.set(key, response, timeout=60)
            return response
        except PriceSourceUnavailable:
            raise
        except Exception:
            raise PriceSourceUnavailable('No se pudieron consultar los pesos de 3R. Reintenta más tarde.') from None
        finally:
            if connection is not None:
                try:
                    connection.close()
                except Exception:
                    pass


def structure_weight(rows, *, columns_pending=False, block_family='12', provider=None):
    quantities = {row['key']: row['quantity'] for row in rows}
    lookup = {'articles': {}, 'fetched_at': None}
    error = ''
    if not settings.THREER_PRICING_ENABLED:
        error = 'Conexión al catálogo de 3R deshabilitada.'
    else:
        try:
            lookup = (provider or SqlWeightProvider()).fetch({MAPPINGS[key][0] for key in WEIGHT_KEYS})
        except PriceSourceUnavailable as exc:
            error = str(exc)
    details, subtotal, pending = [], Decimal(0), 0
    for key, name in zip(WEIGHT_KEYS, WEIGHT_NAMES):
        quantity, sku = quantities.get(key, 0), MAPPINGS[key][0]
        article = lookup['articles'].get(sku, {})
        unit_weight, reason = None, error
        if not error:
            if article.get('status') != 'ready':
                reason = article.get('reason', 'Peso neto no disponible.')
            elif not description_matches(key, article.get('description', '')):
                reason = 'La descripción comercial ya no coincide con la homologación.'
            else:
                unit_weight = article['unit_weight_kg']
        if quantity is None:
            amount, reason = None, 'Cantidad pendiente de confirmar.'
        elif quantity == 0:
            amount = Decimal(0)
        else:
            amount = Decimal(quantity) * unit_weight if unit_weight is not None else None
        if amount is None:
            pending += 1
        else:
            subtotal += amount
        details.append({'key': key, 'name': name, 'sku': sku, 'quantity': quantity,
                        'unit_weight_kg': unit_weight, 'weight_kg': amount,
                        'status': 'ready' if amount is not None else 'pending', 'reason': reason})
    complete = not pending and not columns_pending and block_family == '12'
    note = 'Solo TP50, TP37, columnas C/E y vigabloques. Excluye mortero, acero, rellenos y otros materiales.'
    if block_family != '12':
        note += ' Los bloques TP48/TP40 de 10 cm no están incluidos en este desglose; total de estructura pendiente.'
    if columns_pending:
        note += ' Faltan columnas por confirmar; total pendiente.'
    fetched = lookup['fetched_at']
    display = timezone.localtime(datetime.fromisoformat(fetched)).strftime('%d/%m/%Y %H:%M') if fetched else ''
    return {'rows': details, 'subtotal_kg': subtotal, 'total_kg': subtotal if complete else None,
            'complete': complete, 'pending_count': pending, 'fetched_at': fetched,
            'fetched_display': display, 'source': 'PESO_NETO de los artículos de 3R', 'unit': 'kg',
            'error': error, 'notice': note}
