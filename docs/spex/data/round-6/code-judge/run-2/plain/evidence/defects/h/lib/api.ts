// helper copy of ApiError (same fields as web/src/lib/api.ts), parameter properties unrolled
export class ApiError extends Error {
  status: number; code: string | null; params: Record<string, unknown>; fields: string[]
  constructor(status: number, code: string | null = null, params: Record<string, unknown> = {}, fields: string[] = []) {
    super(code ?? `HTTP ${status}`); this.status = status; this.code = code; this.params = params; this.fields = fields
  }
}
