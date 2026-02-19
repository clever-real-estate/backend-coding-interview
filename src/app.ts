import express from "express";
import type { Request, Response, Express } from "express";
import routes from "./routes/index";

const PORT = process.env.SERVER_PORT || 3000;

const app: Express = express();

app.use(express.json());
app.use("/api", routes);

app.get("/", (req: Request, res: Response) => {
  res.send("hello, world!");
});

app.listen(PORT, () => {
  console.log(
    `Jake E.'s Backend Coding Interview submission is listening on port ${PORT}...`,
  );
});
