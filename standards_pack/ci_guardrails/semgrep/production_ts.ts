// このファイルは Semgrep が読み取る見本です。
// ruleid: project-reader-required-ts
const allProjects = prisma.project.findMany();
// ruleid: project-reader-required-ts
const unfiltered = prisma.project.findMany({});
// ok: project-reader-required-ts
const projects = visibleProjects(organization, viewer);

async function sendNotifications(ids: number[]) {
  // ruleid: await-each-task
  ids.forEach(async (id) => {
    await notify(id);
  });
  // ok: await-each-task
  for (const id of ids) {
    await notify(id);
  }
}
