const test = require('node:test');
const assert = require('node:assert/strict');
const { setImmediate } = require('node:timers/promises');

const { canUpload } = process.env.F01_TARGET === 'buggy'
  ? require('./buggy')
  : require('./fixed');

const roster = [
  { userId: 'aki', teamId: 'blue' },
  { userId: 'ren', teamId: 'red' },
];
const readAki = async () => ({ user: { id: 'aki' } });

test('本人確認の返事が届くまで待ち、青組のアキさんを許可する', async () => {
  let finish;
  const pending = new Promise((resolve) => {
    finish = resolve;
  });
  const decision = canUpload(() => pending, 'blue', roster);

  // 次の処理の順番が来ても、まだ返事を渡していない。
  assert.equal(await Promise.race([decision, setImmediate('確認中')]), '確認中');
  finish({ user: { id: 'aki' } });
  assert.equal(await decision, true);
});

test('本人の情報が届かなければ拒否する', async () => {
  assert.equal(await canUpload(async () => null, 'blue', roster), false);
});

test('本人確認が途中で失敗したら拒否する', async () => {
  const readFailed = async () => {
    throw new Error('確認できませんでした');
  };
  assert.equal(await canUpload(readFailed, 'blue', roster), false);
});

test('本人やチームの番号が不明なら、名簿に同じ値があっても拒否する', async () => {
  for (const id of [undefined, null, '', '  ', 123]) {
    const readUnknown = async () => ({ user: { id } });
    const incomplete = [
      { userId: id, teamId: 'blue' },
      { userId: 'aki', teamId: id },
    ];
    assert.equal(await canUpload(readUnknown, 'blue', incomplete), false);
    assert.equal(await canUpload(readAki, id, incomplete), false);
  }
});

test('名簿が届かなければ拒否する', async () => {
  assert.equal(await canUpload(readAki, 'blue', undefined), false);
});

test('青組のアキさんは、レンさんが所属する赤組では拒否する', async () => {
  assert.equal(await canUpload(readAki, 'red', roster), false);
});

test('名簿の2行目にいる赤組のレンさんも許可する', async () => {
  const readRen = async () => ({ user: { id: 'ren' } });
  assert.equal(await canUpload(readRen, 'red', roster), true);
});

test('開始時に許可しても、続きの操作で退会していたら拒否する', async () => {
  assert.equal(await canUpload(readAki, 'blue', roster), true);
  const afterLeaving = roster.filter((entry) => entry.userId !== 'aki');
  assert.equal(await canUpload(readAki, 'blue', afterLeaving), false);
});
