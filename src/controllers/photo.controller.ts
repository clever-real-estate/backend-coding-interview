import type { Request, Response } from "express";
import { prisma } from "../util/prisma";

const PRISMA_RECORD_NOT_FOUND_ERROR = "P2025";

const createPhoto = async (req: Request, res: Response) => {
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

  console.log(`A user requested to create photo a new photo...`);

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
    const photo = await prisma.photo.create({
      data: {
        externalId: Number(externalId),
        width: Number(width),
        height: Number(height),
        url,
        photographer,
        photographerUrl,
        photographerId: Number(photographerId),
        alt,
      },
    });
    console.log(`Successfully created photo #${photo.id}`);
    return res.status(201).json(photo);
  } catch (error) {
    console.error(error);
    return res.status(500).json({
      error: `Failed to create photo with external id ${externalId}`,
    });
  }
};

const getPhotos = async (_req: Request, res: Response) => {
  console.log("A user requested all photos...");
  try {
    const allPhotos = await prisma.photo.findMany();
    console.log("Successfully fetched all photos");
    return res.status(200).json(allPhotos);
  } catch (error) {
    console.error(error);
    return res.status(500).json({ error: "Failed to fetch photos" });
  }
};

const getPhotoById = async (req: Request, res: Response) => {
  const { id } = req.params;

  console.log(`A user requested photo #${id}...`);
  try {
    const photo = await prisma.photo.findUnique({
      where: { id: Number(id) },
    });

    if (!photo) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    console.log(`Successfully fetched photo #${id}`);
    return res.status(200).json(photo);
  } catch (error) {
    console.error(error);
    return res.status(500).json({ error: `Failed to fetch photo ${id}` });
  }
};

const updatePhoto = async (req: Request, res: Response) => {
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

  const { id } = req.params;

  console.log(`A user requested to update photo ${id}...`);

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
    const photo = await prisma.photo.update({
      where: { id: Number(id) },
      data: {
        externalId: Number(externalId),
        width: Number(width),
        height: Number(height),
        url,
        photographer,
        photographerUrl,
        photographerId: Number(photographerId),
        alt,
      },
    });

    console.log(`Successfully updated photo #${photo.id}`);
    return res.json(photo);
  } catch (error) {
    if (error.code === PRISMA_RECORD_NOT_FOUND_ERROR) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    console.error(error);
    return res.status(500).json({ error: `Failed to update photo #${id}` });
  }
};

const deletePhoto = async (req: Request, res: Response) => {
  const { id } = req.params;

  try {
    const deletedPhoto = await prisma.photo.delete({
      where: { id: Number(id) },
    });
    return res.status(204).send();
  } catch (error) {
    if (error.code === PRISMA_RECORD_NOT_FOUND_ERROR) {
      return res.status(404).json({ error: `Photo #${id} not found` });
    }

    console.error(error);
    return res.status(500).json({ error: `Failed to delete photo #${id}` });
  }
};

export { createPhoto, getPhotos, getPhotoById, updatePhoto, deletePhoto };
