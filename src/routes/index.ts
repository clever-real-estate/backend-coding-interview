import express, { Router } from "express";
import photoRoutes from "./photo.routes";

const router = Router();

router.use("/photos", photoRoutes);

export default router;
