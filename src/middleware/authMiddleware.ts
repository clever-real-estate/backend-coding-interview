import { Request, Response, NextFunction } from "express";
import { verifyToken } from "../auth/jwt";
import { prisma } from "../util/prisma";

export interface AuthRequest extends Request {
  user?: { id: number; email: string };
}

export async function authMiddleware(
  req: AuthRequest,
  res: Response,
  next: NextFunction,
) {
  const authHeader = req.headers.authorization;
  if (!authHeader) return res.status(401).json({ error: "No token provided" });

  const token = authHeader.split(" ")[1];
  if (!token) return res.status(401).json({ error: "Invalid token format" });

  const payload = await verifyToken(token);
  if (!payload) return res.status(401).json({ error: "Invalid token" });

  const user = await prisma.user.findUnique({
    where: { id: payload.id as number },
  });
  if (!user) return res.status(401).json({ error: "User not found" });

  // Attach user info to request
  req.user = { id: user.id, email: user.email };
  next();
}
