import test from 'node:test';
import assert from 'node:assert/strict';
import {openingLabelPosition,overlaps} from '../src/static/croquis/opening-labels.mjs';

test('door labels avoid dimension lines, rotated wall dimensions and previous labels',()=>{
 for(const normal of [{x:0,y:1},{x:1,y:0},{x:0,y:-1},{x:-1,y:0}]) {
  const obstacles=[{x:-3,y:-.7,width:6,height:.02},{x:-3,y:.7,width:6,height:.02},{x:-.7,y:-3,width:.02,height:6},{x:.7,y:-3,width:.02,height:6}];
  for(let i=0;i<4;i++) {
   const box=openingLabelPosition({width:1.3,height:.3},{x:0,y:0},normal,obstacles);
   assert.ok(obstacles.every(o=>!overlaps(box,o)));obstacles.push(box);
  }
 }
});
test('dense plans use a collision-free fallback and results are deterministic',()=>{
 const obstacles=[{x:-10,y:-10,width:20,height:20}],size={width:2,height:.4},anchor={x:0,y:0},normal={x:0,y:1};
 const box=openingLabelPosition(size,anchor,normal,obstacles);
 assert.ok(!overlaps(box,obstacles[0]));
 assert.deepEqual(openingLabelPosition(size,anchor,normal,obstacles),box);
});


test('door label stays inside its actual opening sector for all swings and orientations',async()=>{
 const {doorLabelAnchor}=await import('../src/static/croquis/opening-labels.mjs');
 const {doorSwing}=await import('../src/static/croquis/geometry.mjs');
 for(const wall of [{x1:0,y1:0,x2:4,y2:0},{x1:4,y1:0,x2:0,y2:0},{x1:0,y1:4,x2:0,y2:0},{x1:0,y1:0,x2:3,y2:4}])
  for(const width of [.5,1,1.5,2,3])for(let door_rotation=0;door_rotation<4;door_rotation++) {
   const swing=doorSwing({offset:.5,width,door_rotation},wall),at=doorLabelAnchor(swing);
   const u={x:swing.closed.x-swing.hinge.x,y:swing.closed.y-swing.hinge.y},v={x:swing.open.x-swing.hinge.x,y:swing.open.y-swing.hinge.y};
   const delta={x:at.x-swing.hinge.x,y:at.y-swing.hinge.y};
   assert.ok(delta.x*u.x+delta.y*u.y>0);assert.ok(delta.x*v.x+delta.y*v.y>0);
   assert.ok(Math.hypot(delta.x,delta.y)<width);
  }
});
