import os
import secrets
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Utilisateur
from ..schemas import (
    UtilisateurCreate,
    UtilisateurLogin,
    UtilisateurOut,
    UtilisateurRoleUpdate,
    Token,
)
from ..security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    require_admin,
)

router = APIRouter(prefix="/auth", tags=["Authentification"])

ADMIN_INVITE_CODE = os.getenv("ADMIN_INVITE_CODE", "PACTE-2026").strip()


@router.post("/register", response_model=UtilisateurOut, status_code=status.HTTP_201_CREATED)
def register(user_data: UtilisateurCreate, db: Session = Depends(get_db)):
    existing = db.query(Utilisateur).filter(Utilisateur.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé.")

    if user_data.role not in ["agriculteur", "administrateur"]:
        raise HTTPException(status_code=400, detail="Rôle invalide.")

    if user_data.role == "administrateur":
        code_fourni = (user_data.code_admin or "").strip()
        if not code_fourni or not secrets.compare_digest(
            code_fourni.encode("utf-8"), ADMIN_INVITE_CODE.encode("utf-8")
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Code d'organisation invalide pour créer un compte administrateur.",
            )

    new_user = Utilisateur(
        nom=user_data.nom,
        email=user_data.email,
        mot_de_passe=hash_password(user_data.mot_de_passe),
        role=user_data.role,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(credentials: UtilisateurLogin, db: Session = Depends(get_db)):
    user = db.query(Utilisateur).filter(Utilisateur.email == credentials.email).first()
    if not user or not verify_password(credentials.mot_de_passe, user.mot_de_passe):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect.",
        )

    token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "id_user": user.id_user,
        "email": user.email,
        "role": user.role,
        "nom": user.nom,
    }


@router.get("/me", response_model=UtilisateurOut)
def read_current_user(current_user: Utilisateur = Depends(get_current_user)):
    return current_user


# --- GESTION DES UTILISATEURS (Administrateur uniquement) ---

@router.get("/users", response_model=List[UtilisateurOut])
def lister_utilisateurs(
    db: Session = Depends(get_db),
    admin: Utilisateur = Depends(require_admin),
):
    return db.query(Utilisateur).order_by(Utilisateur.id_user.asc()).all()


@router.patch("/users/{id_user}/role", response_model=UtilisateurOut)
def changer_role_utilisateur(
    id_user: int,
    maj: UtilisateurRoleUpdate,
    db: Session = Depends(get_db),
    admin: Utilisateur = Depends(require_admin),
):
    if maj.role not in ["agriculteur", "administrateur"]:
        raise HTTPException(status_code=400, detail="Rôle invalide.")

    user = db.query(Utilisateur).filter(Utilisateur.id_user == id_user).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable.")

    if user.id_user == admin.id_user and maj.role != "administrateur":
        raise HTTPException(
            status_code=400,
            detail="Impossible de retirer vos propres droits administrateur.",
        )

    user.role = maj.role
    db.commit()
    db.refresh(user)
    return user
