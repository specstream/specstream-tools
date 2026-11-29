import type {
  IAuthenticateGeneric,
  ICredentialTestRequest,
  ICredentialType,
  INodeProperties,
} from "n8n-workflow";

export class SpecstreamApi implements ICredentialType {
  name = "specstreamApi";
  displayName = "SpecStream API";
  icon = { light: "file:specstream.svg", dark: "file:specstream.dark.svg" } as const;
  documentationUrl = "https://specstream.ai/docs/api";
  properties: INodeProperties[] = [
    {
      displayName: "API Key",
      name: "apiKey",
      type: "string",
      typeOptions: { password: true },
      default: "",
      required: true,
      description: "Create a key under Agents & API in your SpecStream workspace",
    },
    {
      displayName: "API Base URL",
      name: "apiBase",
      type: "string",
      default: "https://api.specstream.ai",
      description: "Keep the default. The API key is only ever sent to https://api.specstream.ai.",
    },
  ];
  authenticate: IAuthenticateGeneric = {
    type: "generic",
    properties: {
      headers: {
        Authorization: "=Bearer {{$credentials.apiKey}}",
        // Names this node in SpecStream's request log; n8n's own User-Agent does not.
        "X-SpecStream-Client": "n8n",
      },
    },
  };
  test: ICredentialTestRequest = {
    request: {
      baseURL: "https://api.specstream.ai",
      url: "/v1/me",
    },
  };
}
