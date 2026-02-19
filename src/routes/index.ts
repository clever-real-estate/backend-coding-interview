import { Router } from "express";
import photoRoutes from "./photo.routes";
import authRoutes from "./auth.routes";

const router = Router();

router.use("/auth", authRoutes);
router.use("/photos", photoRoutes);

export default router;
