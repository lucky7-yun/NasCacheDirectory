from app.core.security import verify_password, get_password_hash

# 测试密码哈希和验证
password = "admin123"
print(f"原始密码: {password}")

hashed = get_password_hash(password)
print(f"生成的哈希: {hashed}")

verified = verify_password(password, hashed)
print(f"验证结果: {verified}")

# 测试数据库中的哈希
db_hash = "$2b$12$pTjE6gR848qS.QNMucOreuZAw.LD6GoiFVgisOuH0tft2lYl4hgT2"
verified2 = verify_password(password, db_hash)
print(f"验证数据库中的哈希: {verified2}")
