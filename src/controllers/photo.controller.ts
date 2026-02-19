import type { Request, Response } from "express";
import { prisma } from "../util/prisma";

// TODO: return the correct status code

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
  try {
    const photo = await prisma.photo.create({
      data: {
        externalId: parseInt(externalId as string),
        width: parseInt(width as string),
        height: parseInt(height as string),
        url: url as string,
        photographer: photographer as string,
        photographerUrl: photographerUrl as string,
        photographerId: parseInt(photographerId as string),
        alt: alt as string,
      },
    });
    res.json(photo);
    console.log(`Succesfuuly created photo #${photo.id}`);
  } catch (error) {
    console.error(error);
    res.status(500).json({
      error: `Failed to create photo with external id ${externalId}`,
    });
  }
};

const getPhotos = async (req: Request, res: Response) => {
  console.log("A user requested all photos...");
  try {
    const allPhotos = await prisma.photo.findMany();
    res.json(allPhotos);
    console.log("Successfully fetched all photos");
    // TODO: photo not found
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Failed to fetch photos" });
  }
};

const getPhotoById = async (req: Request, res: Response) => {
  const { id } = req.params;
  const photoId = id as string;

  console.log(`A user requested photo #${photoId}...`);
  try {
    const photo = await prisma.photo.findUnique({
      where: { id: parseInt(photoId) },
    });
    res.json(photo);
    console.log(`Succesfuuly fetched photo #${photoId}`);
    // TODO: photo not found
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: `Failed to fetch photo ${id}` });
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
  try {
    const photo = await prisma.photo.update({
      where: { id: parseInt(id as string) },
      data: {
        id: parseInt(id as string),
        externalId: parseInt(externalId as string),
        width: parseInt(width as string),
        height: parseInt(height as string),
        url: url as string,
        photographer: photographer as string,
        photographerUrl: photographerUrl as string,
        photographerId: parseInt(photographerId as string),
        alt: alt as string,
      },
    });
    res.json(photo);
    console.log(`Succesfuuly updated photo #${photo.id}`);
    // TODO: photo not found, returns the above if it isnt found
  } catch (error) {
    console.error(error);
    res.status(500).json({
      error: `Failed to create photo with external id ${externalId}`,
    });
  }
};

const deletePhoto = async (req: Request, res: Response) => {
  const { id } = req.params;
  const photoId = id as string;

  try {
    const deletedPhoto = await prisma.photo.delete({
      where: { id: parseInt(photoId) },
    });
    res.json(deletedPhoto); // TODO: is this the right response to a del request? cant remember
    console.log(`Successfully delete photo #${photoId}`);
  } catch (error) {
    console.error(error);
    res.status(500).json({
      error: `Failed to delete photo #${photoId}`,
    });
  }
};

export { createPhoto, getPhotos, getPhotoById, updatePhoto, deletePhoto };
