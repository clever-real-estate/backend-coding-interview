import type { Request, Response } from "express";
import bcrypt from "bcrypt";
import { createToken } from "../auth/jwt";
import { createAuthRepo } from "../repositories/auth.repo";
import { prisma } from "../util/prisma";

const authService = createAuthRepo(prisma);

export const register = async (req: Request, res: Response) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({ error: "Missing email or password" });
  }

  try {
    const existingUser = await authService.getByEmail(email);

    if (existingUser) {
      return res.status(400).json({ error: "User already exists" });
    }

    const hashedPassword = await bcrypt.hash(password, 10);
    const user = await authService.create({ email, password: hashedPassword });

    const token = await createToken({ id: user.id, email: user.email });
    return res.status(201).json({ token });
  } catch {
    return res.status(500).json({ error: `Failed to register user ${email}` });
  }
};

export const login = async (req: Request, res: Response) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({ error: "Missing email or password" });
  }

  try {
    const user = await authService.getByEmail(email);

    if (!user) {
      return res.status(400).json({ error: "Invalid credentials" });
    }

    const isValid = await bcrypt.compare(password, user.password);

    if (!isValid) {
      return res.status(400).json({ error: "Invalid credentials" });
    }

    const token = await createToken({ id: user.id, email: user.email });
    return res.status(200).json({ token });
  } catch {
    return res.status(500).json({ error: `Failed to login user ${email}` });
  }
};
