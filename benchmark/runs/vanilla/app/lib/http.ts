export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}

export function errorResponse(error: unknown): Response {
  if (error instanceof ApiError) {
    return Response.json({ error: error.message }, { status: error.status });
  }
  console.error(error);
  return Response.json({ error: "Internal server error" }, { status: 500 });
}

export async function readJson(req: Request): Promise<Record<string, unknown>> {
  let body: unknown;
  try {
    body = await req.json();
  } catch {
    throw new ApiError(400, "Body must be valid JSON");
  }
  if (typeof body !== "object" || body === null || Array.isArray(body)) {
    throw new ApiError(400, "Body must be a JSON object");
  }
  return body as Record<string, unknown>;
}

export function parseAmount(value: unknown): number {
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value <= 0) {
    throw new ApiError(400, "amountCents must be a positive integer");
  }
  return value;
}

export function parseId(value: unknown): number {
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value <= 0) {
    throw new ApiError(400, "id must be a positive integer");
  }
  return value;
}

export function parsePathId(raw: string): number {
  if (!/^[1-9]\d*$/.test(raw)) {
    throw new ApiError(404, "Account not found");
  }
  const id = Number(raw);
  if (!Number.isSafeInteger(id)) {
    throw new ApiError(404, "Account not found");
  }
  return id;
}

export function parseName(value: unknown): string {
  if (typeof value !== "string") {
    throw new ApiError(400, "name must be a non-empty string");
  }
  const name = value.trim();
  if (name.length === 0 || name.length > 200) {
    throw new ApiError(400, "name must be a non-empty string (max 200 characters)");
  }
  return name;
}
