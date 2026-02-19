import { Router } from "express";
import {
  createPhoto,
  getPhotos,
  getPhotoById,
  updatePhoto,
  deletePhoto,
} from "../controllers/photo.controller";
import { authMiddleware } from "../middleware/authMiddleware";

const router = Router();

router.use(authMiddleware);

router.post("/", createPhoto);

router.get("/", getPhotos);
router.get("/:id", getPhotoById);

router.put("/:id", updatePhoto);

router.delete("/:id", deletePhoto);

export default router;
