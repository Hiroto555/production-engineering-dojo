function isValidId(id) {
  return typeof id === 'string' && id.trim().length > 0;
}

// 確定した本人と、対象のチームが名簿の同じ行にあるかを調べる。
function isTeamMember(userId, teamId, memberships) {
  if (!isValidId(userId) || !isValidId(teamId) || !Array.isArray(memberships)) {
    return false;
  }

  return memberships.some(
    (entry) => entry?.userId === userId && entry.teamId === teamId
  );
}

async function canUpload(readSession, teamId, memberships) {
  let session;
  try {
    session = await readSession();
  } catch {
    // 本人確認に失敗したら、許可を出さない。
    return false;
  }

  return isTeamMember(session?.user?.id, teamId, memberships);
}

module.exports = { canUpload };
