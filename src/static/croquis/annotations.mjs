export const annotationSubmitKey=event=>event.key==='Enter' && (event.ctrlKey||event.metaKey) && !event.isComposing;
export const isAnnotation=obj=>['text','arrow','existing_wall'].includes(obj?.kind);
export function moveAnnotation(original,dx,dy,endpoint=null) {
  const result={...original};
  const keys=original.kind==='text'?['x','y']:endpoint?[`x${endpoint}`,`y${endpoint}`]:['x1','y1','x2','y2'];
  for(const key of keys){result[key]=+(original[key]+(key.startsWith('x')?dx:dy)).toFixed(3);if(Math.abs(result[key])>100)return null;}
  if(['arrow','existing_wall'].includes(result.kind)&&Math.hypot(result.x2-result.x1,result.y2-result.y1)<.1)return null;
  return result;
}
export function drawAnnotations(annotations,draw,parent,selected=null) {
  for(const a of annotations) {
    const color=({black:'#172e29',blue:'#174e99',red:'#a52323'})[a.color||'black'];
    const group=draw('g',{'data-object':a.id,'data-annotation':a.kind,cursor:'move'},parent);
    if(a.kind==='existing_wall') {
      draw('line',{x1:a.x1,y1:a.y1,x2:a.x2,y2:a.y2,stroke:color,'stroke-width':.065,'stroke-dasharray':'.24 .14','stroke-linecap':'butt'},group);
      draw('line',{x1:a.x1,y1:a.y1,x2:a.x2,y2:a.y2,stroke:'transparent','stroke-width':.25,'data-annotation-hit':''},group);
      const size=.18,length=Math.hypot(a.x2-a.x1,a.y2-a.y1),ux=(a.x2-a.x1)/length,uy=(a.y2-a.y1)/length;
      const x=(a.x1+a.x2)/2-uy*.20,y=(a.y1+a.y2)/2+ux*.20;
      let angle=Math.atan2(uy,ux)*180/Math.PI;if(angle>90)angle-=180;if(angle< -90)angle+=180;
      draw('text',{x,y,fill:color,'font-size':size,'font-weight':700,'text-anchor':'middle','dominant-baseline':'central',transform:`rotate(${angle} ${x} ${y})`,'paint-order':'stroke',stroke:'#fff','stroke-width':.055,'pointer-events':'none'},group,`${Math.hypot(a.x2-a.x1,a.y2-a.y1).toLocaleString('es-CR',{maximumFractionDigits:2})} m · existente`);
    }
    if(a.kind==='arrow') {
      const angle=Math.atan2(a.y2-a.y1,a.x2-a.x1),head=Math.min(.22,Math.hypot(a.x2-a.x1,a.y2-a.y1)*.35);
      draw('line',{x1:a.x1,y1:a.y1,x2:a.x2,y2:a.y2,stroke:color,'stroke-width':.04,'stroke-linecap':'round'},group);
      draw('path',{d:`M ${a.x2} ${a.y2} L ${a.x2-head*Math.cos(angle-.45)} ${a.y2-head*Math.sin(angle-.45)} L ${a.x2-head*Math.cos(angle+.45)} ${a.y2-head*Math.sin(angle+.45)} Z`,fill:color},group);
      draw('line',{x1:a.x1,y1:a.y1,x2:a.x2,y2:a.y2,stroke:'transparent','stroke-width':.25,'data-annotation-hit':''},group);
    }
    const x=a.kind==='text'?a.x:a.x1,y=a.kind==='text'?a.y:a.y1-.18,size=a.font_size||.25;
    if(a.text && a.kind!=='existing_wall') {
      const labelGroup=draw('g',{'data-annotation-text':'',transform:`rotate(${a.text_rotation||0} ${x} ${y})`},group);
      const text=draw('text',{x,y,fill:color,'font-family':'Arial, sans-serif','font-size':size,'font-weight':700,'paint-order':'stroke',stroke:'#fff','stroke-width':.045,'stroke-linejoin':'round'},labelGroup);
      a.text.replace(/\r\n?/g,'\n').split('\n').forEach((line,i)=>draw('tspan',{x,y:y+i*size*1.3},text,line||' '));
      const bounds=text.getBBox();
      draw('rect',{x:bounds.x-.06,y:bounds.y-.04,width:Math.max(.2,bounds.width+.12),height:Math.max(size,bounds.height+.08),fill:'transparent','data-annotation-hit':''},labelGroup);
      if(a.id===selected)draw('rect',{x:bounds.x-.08,y:bounds.y-.06,width:Math.max(.2,bounds.width+.16),height:bounds.height+.12,fill:'none',stroke:color,'stroke-width':.018,'stroke-dasharray':'.08 .05','data-handle':'selection','pointer-events':'none'},labelGroup);
    }
    if(a.id===selected&&['arrow','existing_wall'].includes(a.kind))for(const n of [1,2]) {
      const handle=draw('g',{'data-object':a.id,'data-endpoint':n,cursor:'crosshair'},group);
      draw('circle',{cx:a[`x${n}`],cy:a[`y${n}`],r:.18,fill:'transparent','pointer-events':'all'},handle);
      draw('circle',{cx:a[`x${n}`],cy:a[`y${n}`],r:.09,fill:'#fff',stroke:color,'stroke-width':.03,'pointer-events':'none'},handle);
    }
  }
}
