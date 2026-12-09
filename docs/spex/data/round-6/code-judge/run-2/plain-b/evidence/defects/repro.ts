import { errorText } from '/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/plain-b/clean/web/src/lib/errors'
import { ApiError } from '/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/plain-b/clean/web/src/lib/api'
for (const st of ['offered','accepted']) console.log('application_not_open state='+st, '->', errorText(new ApiError(409,'application_not_open',{state:st}),'cs'), '|', errorText(new ApiError(409,'application_not_open',{state:st}),'en'))
for (const st of ['rented','repair','retired']) console.log('instrument_not_available state='+st, '->', errorText(new ApiError(409,'instrument_not_available',{state:st}),'cs'))
