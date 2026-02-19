import type { Request, Response } from "express";
import {
  createPhotoRepo,
  PRISMA_RECORD_NOT_FOUND_ERROR,
} from "../repositories/photo.repo";
import { prisma } from "../util/prisma";

const photoService = createPhotoRepo(prisma);

export const createPhoto = async (req: Request, res: Response) => {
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

export const updatePhoto = async (req: Request, res: Response) => {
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
    const photo = await photoService.update(id, {
      externalId: Number(externalId),
      width: Number(width),
      height: Number(height),
      url,
      photographer,
      photographerUrl,
      photographerId: Number(photographerId),
      alt,
    });

    return res.json(photo);
  } catch (error: any) {
    if (error?.code === PRISMA_RECORD_NOT_FOUND_ERROR) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    return res.status(500).json({ error: `Failed to update photo #${id}` });
  }
};

export const deletePhoto = async (req: Request, res: Response) => {
  const id = Number(req.params.id);

  try {
    await photoService.delete(id);
    return res.status(204).send();
  } catch (error: any) {
    if (error?.code === PRISMA_RECORD_NOT_FOUND_ERROR) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    return res.status(500).json({ error: `Failed to delete photo #${id}` });
  }
};
