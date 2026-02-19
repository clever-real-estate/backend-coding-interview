import type { Request, Response } from "express";
import type { AuthRequest } from "../middleware/authMiddleware";
import {
  createPhotoRepo,
  PRISMA_RECORD_NOT_FOUND_ERROR,
} from "../repositories/photo.repo";
import { prisma } from "../util/prisma";

const photoService = createPhotoRepo(prisma);

export const createPhoto = async (req: AuthRequest, res: Response) => {
  if (!req.user) return res.status(401).json({ error: "Unauthorized" });

  const {
    externalId,
    width,
    height,
    url,
    photographer,
    photographerUrl,
    photographerId,
    alt,
  } = req.body;

  if (
    !externalId ||
    !width ||
    !height ||
    !url ||
    !photographer ||
    !photographerUrl ||
    !photographerId ||
    !alt
  ) {
    return res.status(400).json({ error: "Missing required photo fields" });
  }

  try {
    const photo = await photoService.create({
      externalId: Number(externalId),
      width: Number(width),
      height: Number(height),
      url,
      photographer,
      photographerUrl,
      photographerId: Number(photographerId),
      alt,
      userId: req.user.id,
    });

    return res.status(201).json(photo);
  } catch {
    return res.status(500).json({
      error: `Failed to create photo with external id ${externalId}`,
    });
  }
};

export const getPhotos = async (_req: Request, res: Response) => {
  try {
    const photos = await photoService.getAll();
    return res.status(200).json(photos);
  } catch {
    return res.status(500).json({ error: "Failed to fetch photos" });
  }
};

export const getPhotoById = async (req: Request, res: Response) => {
  const id = Number(req.params.id);

  try {
    const photo = await photoService.getById(id);

    if (!photo) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    return res.status(200).json(photo);
  } catch {
    return res.status(500).json({ error: `Failed to fetch photo ${id}` });
  }
};

export const updatePhoto = async (req: AuthRequest, res: Response) => {
  if (!req.user) return res.status(403).json({ error: "Unauthorized" });

  const id = Number(req.params.id);

  const {
    externalId,
    width,
    height,
    url,
    photographer,
    photographerUrl,
    photographerId,
    alt,
  } = req.body;

  if (
    !externalId ||
    !width ||
    !height ||
    !url ||
    !photographer ||
    !photographerUrl ||
    !photographerId ||
    !alt
  ) {
    return res.status(400).json({ error: "Missing required photo fields" });
  }

  try {
    const photo = await photoService.getById(id);

    if (!photo)
      return res.status(404).json({ error: `Photo #${id} not found` });

    if (photo.userId === req.user.id) {
      const modifiedPhoto = await photoService.update(id, {
        externalId: Number(externalId),
        width: Number(width),
        height: Number(height),
        url,
        photographer,
        photographerUrl,
        photographerId: Number(photographerId),
        alt,
      });

      return res.json(modifiedPhoto);
    }

    return res.status(403).json({ error: "Unauthorized" });
  } catch (error: any) {
    if (error?.code === PRISMA_RECORD_NOT_FOUND_ERROR) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    return res.status(500).json({ error: `Failed to update photo #${id}` });
  }
};

export const deletePhoto = async (req: AuthRequest, res: Response) => {
  if (!req.user) return res.status(403).json({ error: "Unauthorized" });

  const id = Number(req.params.id);

  try {
    const photo = await photoService.getById(id);

    if (!photo)
      return res.status(404).json({ error: `Photo #${id} not found` });

    if (photo.userId === req.user.id) {
      await photoService.delete(id);
      return res.status(204).send();
    }

    return res.status(403).json({ error: "Unauthorized" });
  } catch (error: any) {
    if (error?.code === PRISMA_RECORD_NOT_FOUND_ERROR) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    return res.status(500).json({ error: `Failed to delete photo #${id}` });
  }
};
