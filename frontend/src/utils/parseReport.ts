export interface ReportSection {
  heading: string;
  content: string;
}

const SECTION_HEADINGS = [
  "Introduction",
  "Key Findings",
  "Important Facts",
  "Latest Developments",
  "Challenges",
  "Future Scope",
  "Conclusion",
];

/**
 * The backend (agent/prompts.py) instructs the LLM to use these exact
 * section headings, each on its own line. This splits the raw report body
 * into { heading, content } pairs for rendering. Falls back to a single
 * "Report" section if the model didn't follow the format exactly, so
 * nothing is ever silently dropped.
 */
export function parseReportSections(reportBody: string): ReportSection[] {
  const headingPattern = new RegExp(
    `^(${SECTION_HEADINGS.map((h) => h.replace(/\s+/g, "\\s+")).join("|")})\\s*:?\\s*$`,
    "im",
  );

  const lines = reportBody.split("\n");
  const sections: ReportSection[] = [];
  let currentHeading: string | null = null;
  let buffer: string[] = [];

  const flush = () => {
    if (currentHeading) {
      sections.push({ heading: currentHeading, content: buffer.join("\n").trim() });
    }
    buffer = [];
  };

  for (const line of lines) {
    const match = line.match(headingPattern);
    if (match) {
      flush();
      currentHeading = match[1];
    } else {
      buffer.push(line);
    }
  }
  flush();

  if (sections.length === 0) {
    return [{ heading: "Report", content: reportBody.trim() }];
  }
  return sections;
}
