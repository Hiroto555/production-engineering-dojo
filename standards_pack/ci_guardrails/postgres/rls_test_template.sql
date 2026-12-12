-- 空の使い捨て PostgreSQL に管理者で接続し、psql -X -v ON_ERROR_STOP=1 で実行します。
-- 例題の約束は「会員は自社の行だけ読み書きでき、未ログインなら何も見えない」です。
BEGIN;
CREATE ROLE pe_member NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE pe_anon NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE SCHEMA pe_fixture;
CREATE TABLE pe_fixture.docs (
    id integer PRIMARY KEY,
    org text NOT NULL,
    title text NOT NULL
);
INSERT INTO pe_fixture.docs VALUES (1, 'A', 'first'), (2, 'B', 'second');

-- 匿名にも表の操作権限を付け、行ごとの制限が効いたかを切り分けます。
GRANT USAGE ON SCHEMA pe_fixture TO pe_member, pe_anon;
GRANT SELECT, INSERT, UPDATE, DELETE ON pe_fixture.docs TO pe_member, pe_anon;
ALTER TABLE pe_fixture.docs ENABLE ROW LEVEL SECURITY;
-- fixture.org は試験専用。製品では検証済みの利用者と会員情報で所属を決めます。
CREATE POLICY member_docs ON pe_fixture.docs FOR ALL TO pe_member
    USING (org = current_setting('fixture.org', true))
    WITH CHECK (org = current_setting('fixture.org', true));

-- SECURITY INVOKER は呼び出した人の権限で試す指定です。
CREATE FUNCTION pe_fixture.check_member(own_org text, own_id integer, other_org text, other_id integer)
RETURNS void LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    PERFORM set_config('fixture.org', own_org, true);
    RAISE NOTICE 'role=%, org=%, rls=%', current_user, own_org, row_security_active('pe_fixture.docs');
    IF current_user <> 'pe_member' OR NOT row_security_active('pe_fixture.docs') THEN
        RAISE EXCEPTION '会員の試験条件を確認してください';
    END IF;
    IF ARRAY(SELECT id FROM pe_fixture.docs ORDER BY id) <> ARRAY[own_id] THEN
        RAISE EXCEPTION '% 社の表示対象が違います', own_org;
    END IF;

    INSERT INTO pe_fixture.docs VALUES (3, own_org, 'draft');
    UPDATE pe_fixture.docs SET title = 'edited' WHERE id = 3;
    IF NOT EXISTS (SELECT FROM pe_fixture.docs WHERE id = 3 AND title = 'edited') THEN
        RAISE EXCEPTION '自社の行を作成・編集できません';
    END IF;
    DELETE FROM pe_fixture.docs WHERE id = 3;
    IF NOT FOUND THEN RAISE EXCEPTION '自社の行を削除できません'; END IF;

    UPDATE pe_fixture.docs SET title = 'edited' WHERE id = other_id;
    IF FOUND THEN RAISE EXCEPTION '他社の行を編集できました'; END IF;
    DELETE FROM pe_fixture.docs WHERE id = other_id;
    IF FOUND THEN RAISE EXCEPTION '他社の行を削除できました'; END IF;

    -- 許可されない書き込みは権限エラー (42501) だけを期待します。
    BEGIN
        INSERT INTO pe_fixture.docs VALUES (4, other_org, 'draft');
        RAISE EXCEPTION '他社の行を作成できました';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
    BEGIN
        UPDATE pe_fixture.docs SET org = other_org WHERE id = own_id;
        RAISE EXCEPTION '所属変更が権限エラーになりませんでした';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
END $$;

SET LOCAL ROLE pe_member;
SAVEPOINT initial_rows;
SELECT pe_fixture.check_member('A', 1, 'B', 2);
ROLLBACK TO initial_rows;
SELECT pe_fixture.check_member('B', 2, 'A', 1);
ROLLBACK TO initial_rows;

SET LOCAL ROLE pe_anon;
DO $$
BEGIN
    RAISE NOTICE 'role=%, rls=%', current_user, row_security_active('pe_fixture.docs');
    IF current_user <> 'pe_anon' OR NOT row_security_active('pe_fixture.docs') THEN
        RAISE EXCEPTION '匿名の試験条件を確認してください';
    END IF;
    IF EXISTS (SELECT FROM pe_fixture.docs) THEN
        RAISE EXCEPTION '匿名で行が見えました';
    END IF;
    UPDATE pe_fixture.docs SET title = 'edited';
    IF FOUND THEN RAISE EXCEPTION '匿名で行を編集できました'; END IF;
    DELETE FROM pe_fixture.docs;
    IF FOUND THEN RAISE EXCEPTION '匿名で行を削除できました'; END IF;
    BEGIN
        INSERT INTO pe_fixture.docs VALUES (5, 'A', 'draft');
        RAISE EXCEPTION '匿名で行を作成できました';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
END $$;
ROLLBACK;
