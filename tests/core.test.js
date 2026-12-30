const test=require('node:test')
const assert=require('node:assert/strict')
const {layout,size}=require('../core')
test('partial row and padding',()=>{
  const g=layout(false,4,3,3,2,0,0,1,2)
  assert.deepEqual([g.w,g.h,g.boxes],[12,10,[[1,1],[7,1],[1,6]]])
  assert.deepEqual(layout(true,12,10,1,0,4,3,1,2,4).boxes[3],[7,6])
})
test('bounds',()=>{
  for(const args of [[0,2],[4097,1],[3000,3000]])assert.throws(()=>size(...args))
  for(const args of [[13,10,4],[12,10,5],[1024,1024,1]])
    assert.throws(()=>layout(true,args[0],args[1],1,0,4,3,1,2,args[2]))
})
