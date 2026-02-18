const express = require("express");
import type { Request, Response, Express } from "express";

const app: Express = express();
const PORT = process.env.SERVER_PORT;

app.get("/", (req: Request, res: Response) => {
  res.send("hello, world!");
});

app.listen(PORT, () => {
  console.log(
    `Jake E.'s Backend Coding Interview submission is listening on port ${PORT}...`,
  );
});
