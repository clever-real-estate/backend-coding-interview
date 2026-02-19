import { Router } from "express";
import { register, login } from "../controllers/auth.controller";

const router = Router();

/**
 * POST /auth/register
 * @summary Register a new user
 * @tags Authentication
 * @param {object} request.body.required - User credentials, e.g. { "email": "test@test.com", "password": "12345" }
 * @return {object} 201 - { token: "JWT token string" } User registered successfully
 */
router.post("/register", register);

/**
 * POST /auth/login
 * @summary Login an existing user
 * @tags Authentication
 * @param {object} request.body.required - User credentials, e.g. { "email": "test@test.com", "password": "12345" }
 * @return {object} 200 - { token: "JWT token string" } User logged in successfully
 * @return {object} 400 - Missing fields or invalid credentials
 * @return {object} 500 - Internal server error
 */
router.post("/login", login);

export default router;
