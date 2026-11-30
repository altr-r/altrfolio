// One shared record of the four landing sections. SideNav builds its links
// from this record and each section takes its id from its own entry, so an
// id is written once instead of in two places.
export const skillsSection = { id: "skills", label: "Skills" } as const;
export const educationSection = { id: "education", label: "Education" } as const;
export const workSection = { id: "work", label: "My work" } as const;
export const projectsSection = {
  id: "projects",
  label: "My personal projects",
} as const;

export const sections = [
  skillsSection,
  educationSection,
  workSection,
  projectsSection,
] as const;

export type SectionId = (typeof sections)[number]["id"];
