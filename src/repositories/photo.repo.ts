import { prisma } from "../util/prisma";

export const PRISMA_RECORD_NOT_FOUND_ERROR = "P2025";

export type PrismaClientType = typeof prisma;

export const createPhotoRepo = (db: PrismaClientType) => ({
  create(data: {
    externalId: number;
    width: number;
    height: number;
    url: string;
    photographer: string;
    photographerUrl: string;
    photographerId: number;
    alt: string;
    userId: number;
  }) {
    return db.photo.create({ data });
  },

  getAll() {
    return db.photo.findMany();
  },

  getById(id: number) {
    return db.photo.findUnique({
      where: { id },
    });
  },

  update(id: number, data: any) {
    return db.photo.update({
      where: { id },
      data,
    });
  },

  delete(id: number) {
    return db.photo.delete({
      where: { id },
    });
  },
});
