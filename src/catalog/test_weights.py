import json
from decimal import Decimal
from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from .homologation import MAPPINGS
from .weights import SqlWeightProvider, WEIGHT_KEYS, structure_weight
from .sql_prices import PriceSourceUnavailable
from .test_pricing import CONFIG, FakeCursor, fake_provider
from sketches.test_modulation import doc, wall

WEIGHTS = dict(zip(WEIGHT_KEYS, map(Decimal, ('16', '11', '100', '100', '12.5'))))

def article(key='tp50', **changes):
    sku, words = MAPPINGS[key]
    return dict(sku=sku,description=' '.join(words),active='S',sale_unit='UND',storage_unit='UND',unit_weight_kg=WEIGHTS[key],**changes)

def provider():
    result=Mock()
    result.fetch.return_value={'fetched_at':timezone.now().isoformat(),'articles':{MAPPINGS[key][0]:{**article(key),'status':'ready'} for key in WEIGHT_KEYS}}
    return result

def rows():
    return [{'key':key,'quantity':quantity} for key,quantity in zip(WEIGHT_KEYS,(2,3,4,5,6))]+[{'key':'mortar','quantity':9999},{'key':'steel','quantity':9999}]

@override_settings(**CONFIG)
class WeightProviderTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def source(self, records, **changes):
        self.cursor=FakeCursor(records,**changes)
        self.connection=Mock();self.connection.cursor.return_value=self.cursor
        self.connect=Mock(return_value=self.connection)
        return SqlWeightProvider(self.connect)

    def test_bounded_readonly_encrypted_net_weight_query_independent_of_prices(self):
        result=self.source([article()]).fetch({'44648'})
        self.assertEqual(result['articles']['44648']['unit_weight_kg'],Decimal(16))
        self.assertTrue(self.connect.call_args.kwargs['read_only'])
        self.assertEqual(self.connect.call_args.kwargs['encryption'],'require')
        for sql,_ in self.cursor.queries:self.assertTrue(sql.lstrip().startswith('SELECT'))
        sql,params=self.cursor.queries[-1]
        self.assertIn('PESO_NETO',sql);self.assertNotIn('PRECIO',sql);self.assertNotIn('44648',sql)
        self.assertEqual(params,('44648',));self.connection.close.assert_called_once()

    def test_missing_zero_negative_nan_infinity_duplicate_and_nonpiece_weights_are_pending(self):
        for records in ([],[article(),article()],*[ [dict(article(),unit_weight_kg=value)] for value in (None,0,-1,Decimal('NaN'),Decimal('Infinity'))],
                        [dict(article(),sale_unit='PAQ')],[dict(article(),storage_unit='CAJA')],[dict(article(),active='N')]):
            with self.subTest(records=records):
                try: result=self.source(records).fetch({'44648'},refresh=True)
                except PriceSourceUnavailable:continue
                self.assertNotEqual(result['articles']['44648']['status'],'ready')

    def test_cache_keeps_timestamp_and_can_refresh(self):
        source=self.source([article()]);first=source.fetch({'44648'})
        self.assertEqual(source.fetch({'44648'}),first);self.assertEqual(self.connect.call_count,1)
        source.fetch({'44648'},refresh=True);self.assertEqual(self.connect.call_count,2)

    def test_refuses_write_accounts_and_unapproved_articles(self):
        with self.assertRaises(PriceSourceUnavailable):self.source([article()],permission=True).fetch({'44648'})
        source=self.source([])
        for skus in ({'53798'},{'44648;DROP TABLE ARTICULO'}):
            with self.assertRaises(PriceSourceUnavailable):source.fetch(skus)
        with self.settings(THREER_SQL_SCHEMA='x];bad'):
            with self.assertRaises(PriceSourceUnavailable):source.fetch({'44648'})
        self.connect.assert_not_called()

    def test_driver_errors_do_not_disclose_credentials(self):
        source=SqlWeightProvider(Mock(side_effect=RuntimeError('secret; SELECT private')))
        with self.assertRaises(PriceSourceUnavailable) as error:source.fetch({'44648'})
        self.assertNotIn('secret',str(error.exception));self.assertNotIn('private',str(error.exception))

@override_settings(**CONFIG)
class StructureWeightTests(SimpleTestCase):
    def test_only_five_structural_materials_are_summed_from_catalog_without_rounding(self):
        result=structure_weight(rows(),provider=provider())
        self.assertEqual(result['total_kg'],Decimal('1040'))
        self.assertEqual([r['weight_kg'] for r in result['rows']],list(map(Decimal,('32','33','400','500','75'))))
        self.assertEqual(len(result['rows']),5);self.assertTrue(result['complete'])
        source=provider();source.fetch.return_value['articles']['44648']['unit_weight_kg']=Decimal('16.12345678')
        self.assertEqual(structure_weight(rows(),provider=source)['total_kg'],Decimal('1040.24691356'))

    def test_missing_weight_quantity_or_column_confirmation_never_becomes_complete_total(self):
        source=provider();source.fetch.return_value['articles']['44648']['unit_weight_kg']=None
        for data,kw in ((rows(),{'provider':source}),([{'key':'tp50','quantity':None}],{'provider':provider()}),(rows(),{'columns_pending':True,'provider':provider()})):
            result=structure_weight(data,**kw)
            self.assertFalse(result['complete']);self.assertIsNone(result['total_kg'])
        source=provider();source.fetch.return_value['articles']['44648']['description']='OTRO ARTICULO'
        self.assertIsNone(structure_weight(rows(),provider=source)['total_kg'])

    def test_zero_quantities_need_no_weight_but_outage_and_10cm_do_not_invent_totals(self):
        source=provider();source.fetch.side_effect=PriceSourceUnavailable('Sin conexion')
        result=structure_weight(rows(),provider=source)
        self.assertIsNone(result['total_kg']);self.assertEqual(result['subtotal_kg'],0)
        self.assertEqual(structure_weight([],provider=source)['total_kg'],0)
        result=structure_weight([{'key':'tp48','quantity':100}],block_family='10',provider=provider())
        self.assertIsNone(result['total_kg']);self.assertIn('TP48/TP40',result['notice'])
        with self.settings(THREER_PRICING_ENABLED=False):
            source=provider();self.assertIsNone(structure_weight(rows(),provider=source)['total_kg']);source.fetch.assert_not_called()

@override_settings(**CONFIG)
class WeightIntegrationTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user('seller_weights'))

    @patch('catalog.pricing.SqlPriceProvider')
    @patch('catalog.weights.SqlWeightProvider')
    def test_api_recalculates_weights_ignores_browser_totals_and_ui_places_section_before_prices(self,weights,prices):
        weights.return_value=provider();prices.return_value=fake_provider()
        document=doc(wall(),linear_columns=3,t_columns=2)
        response=self.client.post('/api/ticoblock-estimate/',json.dumps({'document':document,'structure_weight':{'total_kg':1}}),content_type='application/json')
        self.assertEqual(response.status_code,200)
        result=response.json()['structure_weight'];self.assertTrue(result['complete']);self.assertNotEqual(result['total_kg'],'1')
        self.assertEqual(Decimal(result['total_kg']),sum(Decimal(r['weight_kg']) for r in result['rows']))
        html=self.client.get('/').content.decode()
        self.assertLess(html.index('id="material-items"'),html.index('id="structure-weight"'))
        self.assertLess(html.index('id="structure-weight"'),html.index('id="pricing"'))
