import express from "express";
import type { Request, Response, Express } from "express";
import routes from "./routes/index";
import expressJSDocSwagger from "express-jsdoc-swagger";
import { options } from "./util/docs/docsConfig";

const PORT = process.env.SERVER_PORT || 3000;

const app: Express = express();

app.use(express.json());
app.use("/api", routes);

app.get("/", (req: Request, res: Response) => {
  res.send("hello, world!");
});

expressJSDocSwagger(app)(options);

app.listen(PORT, () => {
  console.log(
    `Jake E.'s Backend Coding Interview submission is listening on port ${PORT}...`,
  );
});
