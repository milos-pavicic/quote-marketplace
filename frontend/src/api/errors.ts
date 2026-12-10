type ValidationIssue = { loc: (string | number)[]; msg: string }

/** A 422 response as { fieldName: message }, for showing next to each input; {} for anything else. */
export function fieldErrors(error: unknown): Record<string, string> {
  const detail = (error as { detail?: unknown } | null)?.detail
  if (!Array.isArray(detail)) return {}
  return Object.fromEntries(
    (detail as ValidationIssue[]).map((issue) => [String(issue.loc.at(-1)), issue.msg]),
  )
}

/** The API's message for a 401/404/409 ({ detail: "..." }), or a generic one. */
export function errorMessage(error: unknown): string {
  const detail = (error as { detail?: unknown } | null)?.detail
  return typeof detail === 'string' ? detail : 'Something went wrong. Please try again.'
}
