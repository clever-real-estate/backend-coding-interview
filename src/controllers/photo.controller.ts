import type { Request, Response } from "express";
import { stringify } from "node:querystring";

// TODO: replace with db
const photos = [
  {
    name: "photo1",
  },
  {
    name: "photo2",
  },
];

const getPhotos = async (req: Request, res: Response) => {
  try {
    res.json(photos);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Failed to fetch photos" });
  }
};

const getPhotoById = async (req: Request, res: Response) => {
  const { id } = req.params;
  const photoId = id as string;

  try {
    const photo = photos.at(parseInt(photoId) - 1);
    res.json(photo);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: `Failed to fetch photo ${id}` });
  }
};

export { getPhotos, getPhotoById };
