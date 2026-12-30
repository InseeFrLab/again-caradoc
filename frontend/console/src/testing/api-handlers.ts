import { http, HttpResponse } from "msw/http"

import { getStartDemoJobUrl } from "../api/generated/control-api/demo-jobs"
import type { JobStartedResponse } from "../api/generated/control-api/schemas"

// What the APIs answer in a component test when all goes well, with one handler per route. A handler is MSW's word for
// a function that answers a request. A test that needs another answer, such as an error, adds its own handler with
// 'network.use'.
// Each handler takes its address and the type of its answer from the generated client. So when the API changes, the
// address follows, and an answer that is out of date is a type error.
export const successHandlers = [
  http.post<never, never, JobStartedResponse>(getStartDemoJobUrl(), () =>
    HttpResponse.json(
      {
        job_id: "019b6b5e-7c3a-7d10-8f2e-3a5c9d1b4e60",
      },
      {
        status: 202,
      },
    ),
  ),
]
