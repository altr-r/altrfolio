import type { ImageMetadata } from "astro";
import type { TechName } from "@/lib/techLogos";
import unibaseImage from "@/images/projects/unibase.jpg";
import unibaseStartupImage from "@/images/projects/unibase-startup.jpg";
import unibaseAnalyticsImage from "@/images/projects/unibase-analytics.jpg";
import unibaseStartup2Image from "@/images/projects/unibase-startup2.jpg";
import devshongjogImage from "@/images/projects/devshongjog.jpg";
import devshongjogFeedImage from "@/images/projects/devshongjog-feed.jpg";
import devshongjogChallengesImage from "@/images/projects/devshongjog-challenges.jpg";
import devshongjogProjectsImage from "@/images/projects/devshongjog-projects.jpg";
import factorymatchProfileImage from "@/images/projects/factorymatch-profile.jpg";
import factorymatchPreviewImage from "@/images/projects/factorymatch-preview.jpg";
import factorymatchEditImage from "@/images/projects/factorymatch-edit.jpg";
import factorymatchDocsImage from "@/images/projects/factorymatch-docs.jpg";
import monkeyImage from "@/images/projects/monkey-interpreter.png";
import monkeyLexerImage from "@/images/projects/monkey-lexer.png";
import monkeyTokenImage from "@/images/projects/monkey-token.png";
import monkeyTestImage from "@/images/projects/monkey-test.png";
import blackFlagImage from "@/images/projects/black-flag.png";
import blackFlagCliImage from "@/images/projects/black-flag-cli.png";
import blackFlagTargetsImage from "@/images/projects/black-flag-targets.png";
import blackFlagQuickstartImage from "@/images/projects/black-flag-quickstart.png";
import desicratesImage from "@/images/projects/desicrates.jpg";
import desicratesCratesImage from "@/images/projects/desicrates-crates.jpg";
import desicratesDetailImage from "@/images/projects/desicrates-detail.jpg";
import desicratesDetail2Image from "@/images/projects/desicrates-detail2.jpg";

export type CaseDetailBlock = {
  text: string;
  aside: string;
  image: ImageMetadata;
};

export type CaseDetailMeta = {
  label: string;
  value: string;
};

export type CaseDetail = {
  summary: string;
  meta: CaseDetailMeta[];
  blocks: CaseDetailBlock[];
};

export type PortfolioCase = {
  slug: string;
  year: string;
  title: string;
  description: string;
  category: string;
  repoUrl?: string;
  liveUrl?: string;
  stack: TechName[];
  images: ImageMetadata[];
  detail: CaseDetail;
};

export type EducationItem = {
  period: string;
  title: string;
  institution: string;
  place: string;
  note: string;
  category: string;
};

export const workItems: PortfolioCase[] = [
  {
    slug: "devshongjog",
    year: "2026",
    title: "DevShongjog",
    description:
      "Developer community platform: coding challenges, projects, posts, and study groups.",
    category: "Full-stack product",
    repoUrl: "https://github.com/altr-r/DevShongjog-public",
    liveUrl: "https://devshongjog-client.vercel.app/",
    stack: ["React", "Express.js", "Node.js", "MongoDB"],
    images: [devshongjogChallengesImage, devshongjogImage, devshongjogFeedImage, devshongjogProjectsImage],
    detail: {
      summary:
        "A community platform for developers: coding challenges, projects, posts, and study groups. I built the full stack with React and Express on MongoDB.",
      meta: [
        { label: "Role", value: "Full-stack developer" },
        { label: "Duration", value: "2026" },
      ],
      blocks: [
        {
          text: "DevShongjog is a place for developers to practice and collaborate: solve challenges, show projects, post, and form study groups.",
          aside: "Built with the DevShongjog team.",
          image: devshongjogImage,
        },
        {
          text: "Express API with Mongoose models for users, challenges, projects, posts, and communities, JWT auth, and a React client with centralized API config. The backend and database were deployed to Render and Atlas in November 2026.",
          aside: "The original database lives in a teammate's Atlas org; the live deployment uses a fresh cluster.",
          image: devshongjogFeedImage,
        },
        {
          text: "The app is live end to end: the login page renders, the API answers, and the database is connected.",
          aside: "Live at devshongjog-client.vercel.app.",
          image: devshongjogProjectsImage,
        },
      ],
    },
  },

  {
    slug: "unibase",
    year: "2025",
    title: "UniBase",
    description:
      "Startup discovery platform connecting founders with investors, mentors, and incubators.",
    category: "Full-stack product",
    repoUrl: "https://github.com/altr-r/UniBase",
    liveUrl: "https://unibase-frontend-one.vercel.app/",
    stack: ["React", "Express.js", "Node.js", "MySQL", "TiDB Cloud"],
    images: [unibaseImage, unibaseStartupImage, unibaseAnalyticsImage, unibaseStartup2Image],
    detail: {
      summary:
        "A startup discovery platform where founders list startups and investors, mentors, and incubators find them. I built the full stack: a Node.js and Express REST API with JWT auth, and a React frontend on top of MySQL.",
      meta: [
        { label: "Role", value: "Full-stack developer (solo)" },
        { label: "Duration", value: "2025 — 2026" },
      ],
      blocks: [
        {
          text: "UniBase started as a university project: a place for startups to be discovered by the people who fund and guide them. The core problem was matching — founders, investors, mentors, and incubators all needed different views of the same data.",
          aside: "Solo project. Deployed live in November 2026.",
          image: unibaseStartupImage,
        },
        {
          text: "I designed a normalized MySQL schema with foreign keys and many-to-many relations, built the API in layers (routes, controllers, services, database), and secured it with JWT auth, bcrypt hashing, and role-based access. Every endpoint was tested in Postman, including an automated suite.",
          aside: "Raw SQL, no ORM. The database now runs on TiDB Cloud.",
          image: unibaseAnalyticsImage,
        },
        {
          text: "The platform is live with real data: 7 startups, 12 users, and the full founder-investor-mentor graph. The frontend talks to the Render backend, and the whole thing runs on free tiers.",
          aside: "Live at unibase-frontend-one.vercel.app.",
          image: unibaseStartup2Image,
        },
      ],
    },
  },

  {
    slug: "desicrates",
    year: "2025",
    title: "DesiCrates",
    description:
      "Subscription crate web app with Firebase auth and a user dashboard.",
    category: "Full-stack product",
    liveUrl: "https://desicrates.netlify.app/",
    stack: ["React", "Firebase", "Tailwind CSS", "DaisyUI"],
    images: [desicratesImage, desicratesCratesImage, desicratesDetailImage, desicratesDetail2Image],
    detail: {
      summary:
        "A subscription crate web app: curated Desi product boxes with subscriptions, a user dashboard, and protected routes. React and Firebase, live on Netlify.",
      meta: [
        { label: "Role", value: "Solo project" },
        { label: "Duration", value: "2025" },
      ],
      blocks: [
        {
          text: "DesiCrates sells curated subscription boxes. The app needed accounts, protected routes, and a dashboard where users manage subscriptions and profiles.",
          aside: "Live site only: the repository is a private assignment fork.",
          image: desicratesCratesImage,
        },
        {
          text: "React 19 with Tailwind CSS and DaisyUI, Firebase Authentication for login and route protection, React Router v7 for nested and protected routes, and custom hooks to keep components clean.",
          aside: "Modular by design: DaisyUI components and hooks carry the reuse.",
          image: desicratesDetailImage,
        },
        {
          text: "A responsive subscription platform with auth, dashboard, and profile management, deployed on Netlify.",
          aside: "Live at desicrates.netlify.app.",
          image: desicratesDetail2Image,
        },
      ],
    },
  },

];

export const projectItems: PortfolioCase[] = [
  {
    slug: "factorymatch",
    year: "2026",
    title: "FactoryMatch",
    description:
      "B2B sourcing platform for verified Bangladeshi manufacturers. Go backend: auth and workshop profiles.",
    category: "Backend API",
    repoUrl: "https://github.com/altr-r/factorymatch",
    stack: ["Go", "PostgreSQL", "GORM"],
    images: [factorymatchProfileImage, factorymatchPreviewImage, factorymatchEditImage, factorymatchDocsImage],
    detail: {
      summary:
        "A B2B platform connecting buyers with verified Bangladeshi manufacturers — RFQs, quotations, orders, and production tracking. I built the Go backend for registration, login, and workshop profiles.",
      meta: [
        { label: "Role", value: "Backend developer" },
        { label: "Duration", value: "2026" },
      ],
      blocks: [
        {
          text: "FactoryMatch is a sourcing platform for Bangladesh's manufacturing sector. Buyers post requirements; verified workshops quote and deliver.",
          aside: "Built by a six-person university team.",
          image: factorymatchPreviewImage,
        },
        {
          text: "Go with the standard library net/http, GORM over PostgreSQL, bcrypt passwords, and hand-rolled HS256 JWTs. I built the auth routes (register, login, logout, me) and the full workshop profile API with photo uploads, plus Postman collections that run green.",
          aside: "Structure-first, pair style: I write the code, the design stays in Figma.",
          image: factorymatchEditImage,
        },
        {
          text: "Registration and login work end to end with 24-hour tokens, and the workshop profile API covers create, read, update, and photo management.",
          aside: "The backend is the graded deliverable; there is no frontend.",
          image: factorymatchDocsImage,
        },
      ],
    },
  },

  {
    slug: "monkey-interpreter",
    year: "2026",
    title: "Writing an Interpreter in Go",
    description:
      "Monkey, a programming language interpreter in Go, built live on stream.",
    category: "Interpreter · In progress",
    repoUrl: "https://github.com/altr-r/writing-an-interpreter-in-go",
    stack: ["Go"],
    images: [monkeyImage, monkeyLexerImage, monkeyTokenImage, monkeyTestImage],
    detail: {
      summary:
        "Monkey, a programming language interpreter written in Go, built live on my Wild Pointers stream by following Thorsten Ball's Writing an Interpreter in Go. In progress — the stream is the story.",
      meta: [
        { label: "Role", value: "Solo, live on stream" },
        { label: "Duration", value: "2026 — Ongoing" },
      ],
      blocks: [
        {
          text: "Writing an Interpreter in Go walks through building a complete interpreter: lexer, parser, evaluator. I am building it from scratch, live, instead of reading it alone.",
          aside: "Stream project on the Wild Pointers channel.",
          image: monkeyLexerImage,
        },
        {
          text: "Go, one chapter at a time, on stream: lexer first, then parser, then evaluator. The repo grows in public with each session.",
          aside: "The book's test suite checks each piece as it lands.",
          image: monkeyTokenImage,
        },
        {
          text: "In progress. The interpreter is the project; the stream is how it gets built, and the repo is the record.",
          aside: "Follow the build on the Wild Pointers channel.",
          image: monkeyTestImage,
        },
      ],
    },
  },

  {
    slug: "black-flag",
    year: "2026",
    title: "Black Flag",
    description:
      "AI-assisted Linux portability engine: analyze, adapt, and verify apps across Ubuntu, Fedora, and Arch.",
    category: "Hackathon prototype",
    repoUrl: "https://github.com/altr-r/ibm-hackathon",
    stack: ["Python"],
    images: [blackFlagImage, blackFlagCliImage, blackFlagTargetsImage, blackFlagQuickstartImage],
    detail: {
      summary:
        "An AI-assisted Linux portability engine: point it at a Linux application and it analyzes, adapts, and verifies it across Ubuntu, Fedora, and Arch. A hackathon prototype, and my only Python showcase.",
      meta: [
        { label: "Role", value: "Solo, hackathon prototype" },
        { label: "Duration", value: "2026" },
      ],
      blocks: [
        {
          text: "Built for the IBM Hackathon. Linux software often assumes one distro; Black Flag finds those assumptions and fixes them, then proves the result by building and testing in Docker.",
          aside: "Prototype, not a finished product.",
          image: blackFlagCliImage,
        },
        {
          text: "Python. The analyzer reads source with AST parsing for Python and pattern matching for shell and C, an AI planner (local Ollama/Granite or IBM watsonx.ai) or deterministic rules choose adaptations, and Docker containers verify the build on all three distros.",
          aside: "Adaptations are reversible and bounded, drawn from a curated catalog.",
          image: blackFlagTargetsImage,
        },
        {
          text: "The CLI runs analyze, adapt, and install end to end, and packages results as .bfpack archives. It is a prototype: the engine works, the catalog is small.",
          aside: "Built in the hackathon window; the idea is the showcase.",
          image: blackFlagQuickstartImage,
        },
      ],
    },
  },

];

export const skillChips: TechName[] = [
  "Go",
  "Python",
  "JavaScript",
  "React",
  "Node.js",
  "Express.js",
  "Tailwind CSS",
  "PostgreSQL",
  "MySQL",
  "MongoDB",
  "Firebase",
  "GORM",
];


export const educationItems: EducationItem[] = [
  {
    period: "2023 — 2027",
    title: "BSc in Computer Science and Engineering",
    institution: "BRAC University",
    place: "Dhaka",
    note: "Expected 2027.",
    category: "Bachelor's degree",
  },
  {
    period: "2021",
    title: "Higher Secondary Certificate (HSC), Science",
    institution: "Saint Joseph Higher Secondary School",
    place: "",
    note: "",
    category: "Higher secondary",
  },
  {
    period: "2019",
    title: "Secondary School Certificate (SSC), Science",
    institution: "Bindubasini Govt. Boys' High School",
    place: "",
    note: "",
    category: "Secondary",
  },
];

export function getItem(kind: "work" | "project", slug: string) {
  const items = kind === "work" ? workItems : projectItems;
  return items.find((item) => item.slug === slug);
}
