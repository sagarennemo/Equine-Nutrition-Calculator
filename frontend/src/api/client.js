// Where the API runs. Set VITE_API_URL in frontend/.env to point somewhere else.
const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

// An error whose message can be shown to the user as it is.
export class ApiError extends Error {}

// FastAPI sends 422 errors in two shapes:
// - our own HTTPException: {"detail": "Missing value for required nutrient: magnesium"}
// - Pydantic validation:   {"detail": [{"loc": ["body", "meals"], "msg": "..."}, ...]}
function readableDetail(detail) {
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    const messages = [];
    for (const problem of detail) {
      const field = Array.isArray(problem.loc)
        ? problem.loc[problem.loc.length - 1]
        : "";
      messages.push(field ? `${field}: ${problem.msg}` : problem.msg);
    }
    return messages.join(". ");
  }
  return "Something went wrong. Please try again.";
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    // fetch only throws when no answer came back at all (server down, no network)
    throw new ApiError(
      "Could not reach the EquiNutr server. Check that the API is running and try again.",
    );
  }

  if (!response.ok) {
    let detail = null;
    try {
      detail = (await response.json()).detail;
    } catch {
      // the body was not JSON; fall back to the generic message
    }
    throw new ApiError(readableDetail(detail));
  }

  return response.json();
}

export function getWorkloadLevels() {
  return request("/workload-levels");
}

// Upload 1-5 pages of a hay analysis report. The pages are read as one report.
export function readHayAnalysis(files) {
  const form = new FormData();
  for (const file of files) {
    form.append("files", file); // same name as the endpoint's parameter
  }
  // No Content-Type header: the browser sets multipart/form-data with its boundary
  return request("/hay-analysis", { method: "POST", body: form });
}

export function calculateRation(body) {
  return request("/ration", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
