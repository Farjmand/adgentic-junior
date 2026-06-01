interface GenerateResponse {
  report: string;
}

interface ErrorResponse {
  error: string;
}

export async function generateCampaign(prompt: string): Promise<string> {
  const response = await fetch("/api/generate/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt }),
  });

  if (!response.ok) {
    const body = (await response.json()) as ErrorResponse;
    throw new Error(body.error ?? `Request failed with status ${response.status}`);
  }

  const body = (await response.json()) as GenerateResponse;
  return body.report;
}
