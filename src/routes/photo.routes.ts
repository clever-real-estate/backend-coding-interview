import { Router } from "express";
import {
  createPhoto,
  getPhotos,
  getPhotoById,
  updatePhoto,
  deletePhoto,
} from "../controllers/photo.controller";
import {
  authMiddleware,
  requirePhotoOwnership,
} from "../middleware/authMiddleware";

const router = Router();

router.use(authMiddleware);

/**
 * POST /photos
 * @summary Create a new photo
 * @tags Photos
 * @param {object} request.body.required - Photo data, e.g. { "externalId": int, "url": string, "width": int, "height": int, "url": string, "photographer": string, "photographerUrl": string, "photographerId": int, "alt": string }
 * @return {object} 201 - { message: "Photo created successfully", photo: { ... } }
 * @return {object} 400 - Missing required fields or invalid data
 * @return {object} 500 - Internal server error
 */
router.post("/", createPhoto);

/**
 * GET /photos
 * @summary Get all photos
 * @tags Photos
 * @return {array<object>} 200 - List of photos
 * @return {object} 500 - Internal server error
 */
router.get("/", getPhotos);

/**
 * GET /photos/{id}
 * @summary Get a photo by ID
 * @tags Photos
 * @param {string} id.path.required - Photo ID
 * @return {object} 200 - Photo object
 * @return {object} 404 - Photo not found
 * @return {object} 500 - Internal server error
 */
router.get("/:id", getPhotoById);

/**
 * PUT /photos/{id}
 * @summary Update a photo by ID
 * @tags Photos
 * @param {string} id.path.required - Photo ID
 * @param {object} request.body.required - Photo data, e.g. { "externalId": int, "url": string, "width": int, "height": int, "url": string, "photographer": string, "photographerUrl": string, "photographerId": int, "alt": string }
 * @return {object} 200 - { message: "Photo updated successfully", photo: { ... } }
 * @return {object} 400 - Invalid data or missing fields
 * @return {object} 404 - Photo not found
 * @return {object} 500 - Internal server error
 */
router.put("/:id", requirePhotoOwnership, updatePhoto);

/**
 * DELETE /photos/{id}
 * @summary Delete a photo by ID
 * @tags Photos
 * @param {string} id.path.required - Photo ID
 * @return {object} 200 - { message: "Photo deleted successfully" }
 * @return {object} 404 - Photo not found
 * @return {object} 500 - Internal server error
 */
router.delete("/:id", requirePhotoOwnership, deletePhoto);

export default router;
