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

const {frameMap}=require('../core')
test('frame map preserves names and excludes unused cells',()=>{
  const grid=layout(false,4,3,3,2,0,0,1,2)
  const names=['花 2.png','花 10.png','花 11.png']
  const data=frameMap(grid,'图 集.png',names)
  assert.deepEqual(data.frames.map(f=>f.name),names)
  assert.deepEqual(data.frames.map(f=>[f.row,f.column,f.x,f.y]),[[1,1,1,1],[1,2,7,1],[2,1,1,6]])
  assert.throws(()=>frameMap(grid,'a',[]))
  assert.throws(()=>frameMap(grid,'a',[...names,'extra']))
  assert.throws(()=>frameMap({...grid,w:10},'a',names))
})
test('zero spacing and full capacity',()=>{
  const grid=layout(true,16,16,1,0,1,1,0,0,1)
  const data=frameMap(grid,'a',Array(256).fill('same.png'))
  assert.equal(data.frames.at(-1).index,256)
  assert.equal(data.frames.at(-1).x,15)
  assert.equal(data.frames.at(-1).y,15)
})

const {alphaBounds}=require('../core')
test('alpha bounds respect row padding, adjacent cells and outer edges',()=>{
  const data=new Uint8Array(34)
  data[4]=255
  assert.deepEqual(alphaBounds(data,17,5,3,2),{x:0,y:0,width:1,height:1,empty:true})
  data[33]=1
  assert.deepEqual(alphaBounds(data,17,5,3,2),{x:2,y:1,width:1,height:1,empty:false})
  data[8]=128
  assert.deepEqual(alphaBounds(data,17,5,3,2),{x:0,y:0,width:3,height:2,empty:false})
})
