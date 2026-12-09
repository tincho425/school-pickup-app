import createClient from "openapi-fetch";
import type { paths } from "./schema";

export type { paths, components } from "./schema";

export type { ApiErrorBody } from "./error_dict";

export function createApiClient(baseUrl: string) {
  return createClient<paths>({ baseUrl });
}
