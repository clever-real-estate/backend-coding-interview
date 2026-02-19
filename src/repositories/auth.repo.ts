import { prisma } from "../util/prisma";

export type PrismaClientType = typeof prisma;

export const createAuthRepo = (db: PrismaClientType) => ({
  create(data: { email: string; password: string }) {
    return db.user.create({ data });
  },

  getByEmail(email: string) {
    return db.user.findUnique({ where: { email } });
  },
});
