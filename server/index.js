require("dotenv").config();
const express = require("express");
const cors = require("cors");
const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");
const path = require("path");

const app = express();
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, "..", "customer")));

// Temporary storage. Database will replace this next.
const users = [];

app.get("/api/health", (req, res) => {
  res.json({ ok: true, app: "SPEED AWR360 GLOBAL CPU" });
});

app.post("/api/auth/register", async (req, res) => {
  const { name, email, phone, accountType, password } = req.body;
  if (!name || !email || !phone || !password) {
    return res.status(400).json({ message: "Jaza taarifa zote" });
  }
  if (users.find(u => u.email === email || u.phone === phone)) {
    return res.status(400).json({ message: "Email au simu tayari imesajiliwa" });
  }
  const passwordHash = await bcrypt.hash(password, 10);
  users.push({
    name, email, phone, accountType,
    passwordHash,
    approved: accountType !== "special-free"
  });
  res.json({ ok: true });
});

app.post("/api/auth/login", async (req, res) => {
  const { emailOrPhone, password } = req.body;
  const user = users.find(u => u.email === emailOrPhone || u.phone === emailOrPhone);
  if (!user || !(await bcrypt.compare(password, user.passwordHash))) {
    return res.status(401).json({ message: "Email/simu au password si sahihi" });
  }
  if (!user.approved) {
    return res.status(403).json({ message: "Akaunti yako inasubiri kuidhinishwa" });
  }
  const token = jwt.sign(
    { email: user.email },
    process.env.JWT_SECRET || "dev_only_change_me",
    { expiresIn: "7d" }
  );
  res.json({ token, name: user.name });
});

app.post("/api/payment/start", (req, res) => {
  const auth = req.headers.authorization || "";
  if (!auth.startsWith("Bearer ")) {
    return res.status(401).json({ message: "Ingia kwanza" });
  }
  res.json({ message: "Ombi la malipo limepokelewa. Uunganisho wa malipo unafuata." });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log("Running on port " + PORT));
