// Labels use measured SVG boxes, in drawing units, rather than a fixed offset.
export const overlaps=(a,b,gap=.06)=>a.x<b.x+b.width+gap&&a.x+a.width+gap>b.x&&a.y<b.y+b.height+gap&&a.y+a.height+gap>b.y;
export function openingLabelPosition(size,anchor,normal,obstacles) {
  const tangent={x:-normal.y,y:normal.x};
  const at=(distance,slide)=>({x:anchor.x+normal.x*distance+tangent.x*slide-size.width/2,y:anchor.y+normal.y*distance+tangent.y*slide-size.height/2,...size});
  for(const distance of [.30,-.30,.55,-.55,.85,-.85,1.2,-1.2,1.7,-1.7,2.3,-2.3,3,-3])
    for(const slide of [0,.35,-.35,.7,-.7,1.1,-1.1]) {
      const box=at(distance,slide);if(!obstacles.some(o=>overlaps(box,o)))return box;
    }
  // Dense plans still get a readable label beyond the existing obstacles.
  const right=Math.max(anchor.x,...obstacles.map(o=>o.x+o.width));
  return {x:right+.15,y:anchor.y-size.height/2,...size};
}

// Centroid of the quarter-circle swept by the door; follows all four swings.
export function doorLabelAnchor({hinge,closed,open}) {
  const factor=4/(3*Math.PI);
  return {x:hinge.x+factor*(closed.x-hinge.x+open.x-hinge.x),y:hinge.y+factor*(closed.y-hinge.y+open.y-hinge.y)};
}
