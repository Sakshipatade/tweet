import secrets
from fastapi import Request, Depends,Body, status,APIRouter
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import Annotated
from datetime import datetime, timezone, timedelta


from tweet.database import get_db
from tweet.models.user import User
from tweet.models.session import UserSession
from tweet.security import verifyPassword,hashToken

router = APIRouter()

dbSession = Annotated[Session, Depends(get_db)]

# identifies and returns the valid session.
def getCurrentSession(request: Request, db: dbSession):
    token = request.headers.get("Authorization")

    if not token:
        return None

    parts = token.split()

    if len(parts) != 2:
        return None

    token_type, token_id = parts

    if token_type != "Bearer" or not token_id:
        return None

    token_hash = hashToken(token_id)

    try:
        session = db.scalar(
            select(UserSession).where(
                UserSession.token_hash == token_hash,
                UserSession.is_revoked.is_(False),
                UserSession.expires_at > datetime.now(timezone.utc)
            )
        )
        return session

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve authenticated session"
        ) from exc


# identifies and returns the user associated with that session.
def getCurrentUser(db:dbSession, current_session:UserSession | None = Depends(getCurrentSession)):

    if current_session is None:
        return None
   
    try:
        user = db.scalar(
            select(User).where(User.user_id == current_session.user_id))

        if user is None or not user.is_active:
            return None
        
        return user
    
    except SQLAlchemyError as exc:
        raise HTTPException(detail="Failed to retrieve authenticated user", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from exc


#    Old way for finding the token
#     for tk in TOKENS:
#         if tk.get("token") == token_id:
#             try:
#                 user = db.scalar(select(User).where(User.user_id == tk.get("user_id")))
#             except SQLAlchemyError as exc:
#                 raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Failed to retrieve authenticated user") from exc
#             return user
#     return None
# this method tells -> This request is coming from user x and the request is authenticated



# login
@router.post("/login")
def loginUser(db:dbSession,username:str=Body(...), password:str = Body(...)):
    try:
        user = db.scalar(select(User).where(User.username == username))
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database failed to retrieve user") from exc
    
    if user is None:
        raise HTTPException(detail="User not found", status_code=status.HTTP_404_NOT_FOUND)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive"
        )
    
    if not verifyPassword(password, user.password):
        raise HTTPException(detail="Invalid Password", status_code=status.HTTP_400_BAD_REQUEST)
    
    try:
        db.execute(update(UserSession)
            .where(
                UserSession.user_id == user.user_id,
                UserSession.is_revoked.is_(False)
            )
            .values(is_revoked= True)
            )

        # token = ''.join(random.choices(string.ascii_letters + string.digits, k=6)) #generating random token

        token = secrets.token_urlsafe(32) #generates a cryptographically secure random token.
        token_hash = hashToken(token) #converts that token into a SHA-256 hash

        expires_at = datetime.now(timezone.utc)+timedelta(days=7) #This sets the session expiry to seven days after login. 

        new_session = UserSession(
            user_id = user.user_id,
            token_hash = token_hash,
            expires_at = expires_at
        )
        db.add(new_session)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(detail="Failed to create login session", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from exc

    return JSONResponse(content={"msg": "login successful","token": f"Bearer {token}"},status_code=status.HTTP_200_OK)

    #Old Way:
    # Creating a list containing everything except this that user's tokens, then put those contents back into the existing TOKENS list.
    # TOKENS[:] = [tk for tk in TOKENS if tk.get("user_id") != user.user_id]

    # appending new token
    # TOKENS.append({"token":token, "user_id":user.user_id})
    # return JSONResponse(content={"msg":"login successful", "token": f'Bearer {token}'}, status_code=status.HTTP_200_OK)
       


@router.post("/logout")
def logoutUser(db:dbSession, current_session:UserSession |None = Depends(getCurrentSession)):
    if current_session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="User is Unauthorized")

    try:
        current_session.is_revoked = True
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(detail="Failed to logout user", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from exc

    return JSONResponse(content="Logout Successful...", status_code=status.HTTP_200_OK)
    
    
@router.post("/logout-all")
def logoutAllSessionsOfUser(db:dbSession, current_user:User |None = Depends(getCurrentUser)):

    if current_user is None:
        raise HTTPException(detail="User is unauthorized", status_code=status.HTTP_401_UNAUTHORIZED)

    try:
        result = db.execute(update(UserSession).where(UserSession.user_id == current_user.user_id, UserSession.is_revoked.is_(False))
        .values(is_revoked = True))

        revoked_count = result.rowcount
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(detail="Failed to logout from all sessions", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from exc
    
    return JSONResponse(
        content={
            "msg": "Logout from all devices successfully",
            "revoked_sessions": revoked_count
        },
        status_code=status.HTTP_200_OK
    )



        


