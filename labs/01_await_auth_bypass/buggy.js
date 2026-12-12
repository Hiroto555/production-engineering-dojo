// テスト用の代役。正しい所属でも必ず拒否する。
async function canUpload() {
  return false;
}

module.exports = { canUpload };
