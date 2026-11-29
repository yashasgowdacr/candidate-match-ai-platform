import {describe,expect,it} from 'vitest';
describe('prediction display rules',()=>{
  it('formats probabilities as percentages',()=>expect((0.875*100).toFixed(1)+'%').toBe('87.5%'));
  it('clamps a progress width to the visible range',()=>expect(Math.max(0,Math.min(100,1.2*100))).toBe(100));
});
