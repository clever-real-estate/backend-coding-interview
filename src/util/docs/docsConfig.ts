const ENV = process.env.ENV;

export const options = {
  info: {
    version: "1.0.0",
    title: "Albums store",
    license: {
      name: "MIT",
    },
  },
  security: {
    BasicAuth: {
      type: "http",
      scheme: "basic",
    },
  },
  baseDir: `${__dirname}/../..`,
  filesPattern: ["../dist/routes/**/*.js"],
  enableDefinitionPaths: true,
  swaggerUIPath: "/api-docs",
  exposeSwaggerUI: ENV === "dev" ? true : false,
  exposeApiDocs: ENV === "dev" ? true : false,
  apiDocsPath: "/v1/api-docs",
};
