from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.core.security import verify_password, create_access_token
from app.db.session import get_db
from app.db.models.user import User
from app.schemas.auth import Token, LoginForm

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/login", response_model=Token)
def login(form: LoginForm, db: Session = Depends(get_db)):
    try:
        if form.phone:
            user = db.query(User).filter(User.phone == form.phone).first()
            identity = form.phone
        elif form.username:
            user = db.query(User).filter(User.username == form.username).first()
            identity = form.username
        else:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="手机号不能为空",
            )

        if not user:
            logger.error(f"用户不存在: {identity}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="手机号或密码错误",
            )

        if not verify_password(form.password, user.password_hash):
            logger.error(f"密码验证失败: {identity}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="手机号或密码错误",
            )

        if user.status != "0":
            logger.error(f"用户已被禁用: {identity}")
            raise HTTPException(status_code=400, detail="用户已被禁用")

        access_token = create_access_token(subject=user.id)
        return Token(access_token=access_token)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"登录时发生错误: {str(e)}")
        # 在开发环境中返回异常信息以便调试
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"服务器内部错误: {str(e)}",
        )

