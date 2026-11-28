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
