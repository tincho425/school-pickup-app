import { createApiClient } from "api-client";

const baseUrl = process.env.API_BASE_URL ?? "http://localhost:8000";

export const api = createApiClient(baseUrl);
