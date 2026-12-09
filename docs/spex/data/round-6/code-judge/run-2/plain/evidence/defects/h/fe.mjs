import fs from 'fs'
import { ApiError } from './lib/api.ts'
import { errorText } from './lib/errors.ts'
for (const l of fs.readFileSync('bodies.jsonl','utf8').trim().split('\n')) {
  const {code,params}=JSON.parse(l).detail
  const e=new ApiError(409,code,params)
  console.log(code, JSON.stringify(params), '\n  cs:', errorText(e,'cs'), '\n  en:', errorText(e,'en'))
}
