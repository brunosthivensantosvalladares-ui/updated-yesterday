import streamlit as st
import pandas as pd
import os
import json
import hashlib
import secrets
from sqlalchemy import create_engine, text
from datetime import datetime, time, timedelta
from io import BytesIO
from fpdf import FPDF
import time as time_module
import requests
import re
import streamlit.components.v1 as components

# --- CONFIGURAÇÕES GLOBAIS E CORES ---
NOME_SISTEMA = "Updated Yesterday"
SLOGAN = "Nós não dependemos de sorte.<br>Planejamento é o que nos move."
LOGO_URL = "https://i.postimg.cc/rwQs1cpc/Design-sem-nome-(2).png"
BG_LOGIN_URL = "data:image/webp;base64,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"

# Imagens da interface: prioriza arquivos locais e valida a imagem remota.
import base64
from pathlib import Path
from PIL import Image

HALLEY_URL = "https://i.postimg.cc/5tBtrL6C/Whats-App-Image-2026-07-23-at-22-35-53.png"
_LOGO_RESERVA = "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"

@st.cache_data(ttl=3600, show_spinner=False)
def _imagem_interface(nome, url):
    try:
        local = Path(__file__).resolve().parent / nome
        if local.is_file():
            dados = local.read_bytes()
        else:
            resposta = requests.get(url, timeout=(2, 3))
            resposta.raise_for_status()
            dados = resposta.content
        with Image.open(BytesIO(dados)) as imagem:
            saida = BytesIO()
            imagem.convert("RGBA").save(saida, format="PNG")
            return saida.getvalue()
    except Exception:
        return None

def _logo_lateral():
    dados = _imagem_interface("logo.png", LOGO_URL)
    return "data:image/png;base64," + (base64.b64encode(dados).decode("ascii") if dados else _LOGO_RESERVA)

def _avatar_halley():
    dados = _imagem_interface("mr_halley.png", HALLEY_URL)
    return Image.open(BytesIO(dados)).copy() if dados else "🤖"

# ======================================================================================
# JANELAS: solicitações PCM <-> Logística (urgente, preventiva, intervenção programada, reforma)
# ======================================================================================
import re as _re
import smtplib
import threading
from email.message import EmailMessage

LOGISTICA_TIPOS = {
    "urgente": "🚨 Parada urgente",
    "preventiva": "🛠️ Preventiva",
    "intervencao_programada": "🔧 Intervenção programada",
    "reforma": "🏗️ Reforma",
}
LOGISTICA_TIPOS_TXT = {
    "urgente": "Parada urgente",
    "preventiva": "Preventiva",
    "intervencao_programada": "Intervenção programada",
    "reforma": "Reforma",
    "corretiva_maior": "Corretiva maior",          # tipo antigo (registros já criados)
}
LOGISTICA_TIPO_OS = {
    "urgente": "Corretiva",
    "preventiva": "Preventiva",
    "intervencao_programada": "Intervenção programada",
    "reforma": "Intervenção programada",
    "corretiva_maior": "Intervenção programada",
}
LOGISTICA_RISCOS = ["Baixo", "Moderado", "Alto", "Crítico"]
LOGISTICA_STATUS_ICONE = {"Pendente": "🟡", "Aprovada": "🟢", "Recusada": "🔴", "Remarcada": "🟠", "Cancelada": "⚪"}
LOGISTICA_ANTECEDENCIA_MIN_H = 24   # decidir com menos horas que isso antes do fim do período conta como "tardio"
PERFIS_PCM = ("admin", "pcm")
PERFIS_DECISAO_LOGISTICA = ("logistica", "admin")


def _rotulo_tipo(tipo):
    return LOGISTICA_TIPOS.get(tipo) or "🔧 " + LOGISTICA_TIPOS_TXT.get(tipo, str(tipo))


def garantir_tabelas_logistica(engine):
    """Cria/atualiza as tabelas da Logística (idempotente). O histórico é somente-inserção."""
    comandos = [
        """CREATE TABLE IF NOT EXISTS solicitacoes_logistica (
            id SERIAL PRIMARY KEY,
            empresa_id TEXT NOT NULL,
            tipo_solicitacao VARCHAR(30),
            numero_os INTEGER,
            prefixo TEXT NOT NULL,
            status VARCHAR(30) DEFAULT 'Pendente',
            risco_operacional VARCHAR(20) DEFAULT 'Baixo',
            data_sugerida DATE,
            data_contraproposta DATE,
            tempo_box_horas NUMERIC(10,2),
            justificativa TEXT,
            criado_por TEXT,
            aprovado_por TEXT,
            data_criacao TIMESTAMP DEFAULT NOW(),
            data_decisao TIMESTAMP
        )""",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS descricao TEXT",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS id_tarefa INTEGER",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS recusa_tardia BOOLEAN DEFAULT FALSE",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS justificativa_decisao TEXT",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS data_sugerida_fim DATE",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS data_aprovada DATE",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS id_chamado INTEGER",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS area_destino TEXT",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS executor TEXT",
        "ALTER TABLE solicitacoes_logistica ADD COLUMN IF NOT EXISTS tipo_os TEXT",
        """CREATE TABLE IF NOT EXISTS historico_logistica (
            id SERIAL PRIMARY KEY,
            solicitacao_id INTEGER,
            usuario TEXT,
            acao TEXT,
            detalhe TEXT,
            data_evento TIMESTAMP DEFAULT NOW()
        )""",
        "ALTER TABLE historico_logistica ADD COLUMN IF NOT EXISTS empresa_id TEXT",
        "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS email TEXT",
        "CREATE INDEX IF NOT EXISTS idx_sol_log_emp_status ON solicitacoes_logistica (empresa_id, status)",
        "CREATE INDEX IF NOT EXISTS idx_hist_log_sol ON historico_logistica (solicitacao_id)",
        """CREATE OR REPLACE FUNCTION uy_historico_imutavel() RETURNS trigger AS $fn$
        BEGIN
            RAISE EXCEPTION 'historico_logistica é imutável: somente inserção é permitida';
            RETURN NULL;
        END;
        $fn$ LANGUAGE plpgsql""",
        "DROP TRIGGER IF EXISTS trg_historico_logistica_imutavel ON historico_logistica",
        """CREATE TRIGGER trg_historico_logistica_imutavel
           BEFORE UPDATE OR DELETE ON historico_logistica
           FOR EACH ROW EXECUTE FUNCTION uy_historico_imutavel()""",
    ]
    with engine.connect() as conn:
        for i, sql in enumerate(comandos):
            try:
                conn.execute(text(sql))
                conn.commit()
            except Exception:
                conn.rollback()
                if i == 0:      # sem a tabela principal não adianta continuar
                    raise


@st.cache_resource(show_spinner=False)
def _iniciar_logistica_uma_vez():
    garantir_tabelas_logistica(get_engine())
    return True


def registrar_historico_logistica(solicitacao_id, usuario, acao, detalhe, conn=None, empresa_id=None):
    """Grava o respaldo operacional. Com `conn`, participa da mesma transação da decisão."""
    sql = text("""
        INSERT INTO historico_logistica (solicitacao_id, empresa_id, usuario, acao, detalhe)
        VALUES (:sid, :eid, :usr, :acao, :det)
    """)
    params = {"sid": int(solicitacao_id), "eid": None if empresa_id is None else str(empresa_id),
              "usr": str(usuario), "acao": str(acao), "det": str(detalhe)}
    if conn is not None:
        conn.execute(sql, params)
        return
    with get_engine().connect() as c:
        c.execute(sql, params)
        c.commit()


def _data_br(valor):
    try:
        if valor is None or pd.isna(valor):
            return "—"
        return pd.to_datetime(valor).strftime("%d/%m/%Y")
    except Exception:
        return "—"


def _txt(valor, padrao=""):
    """Texto seguro: None/NaN/vazio viram o padrão."""
    try:
        if valor is None or pd.isna(valor) or not str(valor).strip():
            return padrao
    except Exception:
        pass
    return str(valor)


def _flag(valor):
    try:
        return bool(valor) and not pd.isna(valor)
    except Exception:
        return False


def _val(obj, chave, padrao=None):
    """Lê um campo de dict/Series tratando ausente/None/NaN."""
    try:
        v = obj.get(chave, padrao)
    except Exception:
        return padrao
    try:
        if v is None or pd.isna(v):
            return padrao
    except Exception:
        pass
    return v


def _como_data(valor):
    return pd.to_datetime(valor).date()


def _horas_ate_data(valor):
    """Horas entre agora e as 08:00 da data informada (referência de início do expediente)."""
    try:
        alvo = datetime.combine(_como_data(valor), datetime.min.time()).replace(hour=8)
        return (alvo - datetime.now()).total_seconds() / 3600
    except Exception:
        return 9999.0


def _fim_periodo(row):
    return _val(row, "data_sugerida_fim") or _val(row, "data_sugerida")


def _listar_prefixos(engine, emp_id):
    try:
        df = pd.read_sql(text("""
            SELECT DISTINCT prefixo FROM tarefas WHERE empresa_id = :eid AND prefixo IS NOT NULL AND prefixo <> ''
            UNION SELECT DISTINCT prefixo FROM medidores_frota WHERE empresa_id = :eid AND prefixo IS NOT NULL
            UNION SELECT DISTINCT prefixo FROM planos_master WHERE empresa_id = :eid AND prefixo IS NOT NULL
            ORDER BY 1
        """), engine, params={"eid": str(emp_id)})
        return [str(p) for p in df["prefixo"].tolist()]
    except Exception:
        return []


def _atualizar_status_chamado(conn, emp_id, id_chamado, novo_status, somente_se=None):
    if id_chamado is None:
        return
    sql = "UPDATE chamados SET status = :s WHERE id = :id AND empresa_id = :eid"
    params = {"s": novo_status, "id": int(id_chamado), "eid": str(emp_id)}
    if somente_se:
        sql += " AND status = :antes"
        params["antes"] = somente_se
    conn.execute(text(sql), params)


def _criar_tarefa_agenda(engine, conn, emp_id, sol, data_execucao, numero_os=None, inicio_janela=None, fim_janela=None):
    """Insere a OS na Agenda Principal e devolve (id_tarefa, numero_os)."""
    numero_os = int(numero_os) if numero_os else obter_proxima_os(engine, emp_id)
    tipo = str(_val(sol, "tipo_solicitacao", ""))
    id_chamado = _val(sol, "id_chamado")
    prefixo = str(sol["prefixo"])
    data_os = _como_data(data_execucao)
    servico = _txt(_val(sol, "descricao"))
    partes = [f"[Janela: {LOGISTICA_TIPOS_TXT.get(tipo, tipo)}] {servico}".strip(),
              f"Risco: {_txt(_val(sol, 'risco_operacional'), '—')}"]
    if _val(sol, "tempo_box_horas") is not None:
        partes.append(f"Box estimado: {float(sol['tempo_box_horas']):g} h")
    h_prox, o_prox = obter_medidor_proximo(engine, emp_id, prefixo, data_os)
    partes.append(f"[Leitura Ref: Horímetro {h_prox}h, Odômetro {o_prox}km]")
    hora_inicio = inicio_janela.strftime("%H:%M") if inicio_janela is not None else "00:00"
    hora_fim = fim_janela.strftime("%H:%M") if fim_janela is not None else "00:00"
    id_tarefa = conn.execute(text("""
        INSERT INTO tarefas (data, executor, prefixo, inicio_disp, fim_disp, descricao, area, tipo_os,
                             turno, id_chamado, origem, empresa_id, numero_os)
        VALUES (:dt, :ex, :pr, :hora_ini, :hora_fim, :ds, :ar, :tp, 'Não definido', :ic, :og, :eid, :nos)
        RETURNING id
    """), {"dt": str(data_os), "ex": _txt(_val(sol, "executor")), "pr": prefixo, "ds": " | ".join(partes),
           "hora_ini": hora_inicio, "hora_fim": hora_fim,
           "ar": _txt(_val(sol, "area_destino"), "Mecânica"),
           "tp": _txt(_val(sol, "tipo_os")) or LOGISTICA_TIPO_OS.get(tipo, "Corretiva"),
           "ic": None if id_chamado is None else int(id_chamado),
           "og": "Chamado" if id_chamado is not None else "Logística",
           "eid": str(emp_id), "nos": numero_os}).scalar()
    return int(id_tarefa), int(numero_os)


# ---------------------------------- ações (transações) ----------------------------------
def _criar_solicitacao(engine, conn, emp_id, usuario, d):
    """Cria a solicitação dentro da transação `conn` (quem chama faz o commit)."""
    hoje = datetime.now().date()
    urgente = d["tipo"] == "urgente"
    inicio = hoje if urgente else d["inicio"]
    fim = None if urgente else d["fim"]
    id_chamado = d.get("id_chamado")
    sid = conn.execute(text("""
        INSERT INTO solicitacoes_logistica
            (empresa_id, tipo_solicitacao, prefixo, status, risco_operacional, data_sugerida, data_sugerida_fim,
             tempo_box_horas, descricao, justificativa, criado_por, id_chamado, area_destino, executor, tipo_os)
        VALUES (:eid, :tipo, :pref, 'Pendente', :risco, :ini, :fim, :box, :desc, :obs, :usr, :ic, :ar, :ex, :tp)
        RETURNING id
    """), {"eid": str(emp_id), "tipo": d["tipo"], "pref": d["prefixo"], "risco": d["risco"], "ini": inicio, "fim": fim,
           "box": float(d["box"]), "desc": d["descricao"], "obs": d.get("observacoes", ""), "usr": str(usuario),
           "ic": None if id_chamado is None else int(id_chamado), "ar": d.get("area"), "ex": d.get("executor"),
           "tp": d.get("tipo_os")}).scalar()
    detalhe = (f"{LOGISTICA_TIPOS_TXT[d['tipo']]} do veículo {d['prefixo']} | risco {d['risco']} | "
               + ("data " + _data_br(inicio) if urgente else f"período {_data_br(inicio)} a {_data_br(fim)}")
               + f" | box {float(d['box']):g} h | serviço: {d['descricao']}"
               + (f" | obs.: {d['observacoes']}" if d.get("observacoes") else "")
               + (f" | origem: chamado #{int(id_chamado)}" if id_chamado is not None else ""))
    if urgente:
        existente = d.get("tarefa_existente")
        if existente:
            id_tarefa, numero_os = existente
        else:
            sol = {"tipo_solicitacao": "urgente", "prefixo": d["prefixo"], "risco_operacional": d["risco"],
                   "tempo_box_horas": float(d["box"]), "descricao": d["descricao"], "id_chamado": id_chamado,
                   "area_destino": d.get("area"), "executor": d.get("executor"), "tipo_os": d.get("tipo_os")}
            id_tarefa, numero_os = _criar_tarefa_agenda(engine, conn, emp_id, sol, hoje)
            _atualizar_status_chamado(conn, emp_id, id_chamado, "Agendado")
        conn.execute(text("UPDATE solicitacoes_logistica SET id_tarefa = :t, numero_os = :n WHERE id = :id"),
                     {"t": int(id_tarefa), "n": int(numero_os), "id": int(sid)})
        detalhe += f" | OS {numero_os} incluída direto na Agenda"
    else:
        _atualizar_status_chamado(conn, emp_id, id_chamado, "Aguardando Janela")
    registrar_historico_logistica(sid, usuario, "CRIACAO", detalhe, conn=conn, empresa_id=emp_id)
    return int(sid)


def _aprovar(engine, emp_id, usuario, row, data_escolhida=None, inicio_janela=None, fim_janela=None):
    sid = int(row["id"])
    urgente = str(row["tipo_solicitacao"]) == "urgente"
    if not urgente:
        hoje = datetime.now().date()
        ini = max(_como_data(row["data_sugerida"]), hoje)
        fim = max(_como_data(_fim_periodo(row)), ini)
        if data_escolhida is None or not (ini <= _como_data(data_escolhida) <= fim):
            return False, f"Escolha uma data dentro do período ({_data_br(ini)} a {_data_br(fim)})."
    if (inicio_janela is None) != (fim_janela is None):
        return False, "Informe os dois horários ou deixe ambos em branco."
    if inicio_janela is not None and fim_janela <= inicio_janela:
        return False, "O horário de fim deve ser posterior ao horário de início."
    with engine.begin() as conn:
        ok = conn.execute(text("""
            UPDATE solicitacoes_logistica SET status = 'Aprovada', aprovado_por = :usr, data_decisao = NOW(),
                   data_aprovada = :da
            WHERE id = :id AND empresa_id = :eid AND status = 'Pendente' RETURNING id
        """), {"usr": str(usuario), "id": sid, "eid": str(emp_id),
               "da": None if urgente else _como_data(data_escolhida)}).fetchone()
        if not ok:
            return False, "Esta solicitação já foi decidida por outra pessoa."
        if urgente:
            detalhe = "Logística ciente da parada urgente; veículo liberado para a oficina."
            msg = "Ciência registrada. Veículo liberado para a oficina."
        else:
            id_tarefa, numero_os = _criar_tarefa_agenda(engine, conn, emp_id, row, data_escolhida, inicio_janela=inicio_janela, fim_janela=fim_janela)
            conn.execute(text("UPDATE solicitacoes_logistica SET id_tarefa = :t, numero_os = :n WHERE id = :id"),
                         {"t": id_tarefa, "n": numero_os, "id": sid})
            _atualizar_status_chamado(conn, emp_id, _val(row, "id_chamado"), "Agendado")
            faixa_horaria = (f" das {inicio_janela:%H:%M} às {fim_janela:%H:%M}"
                             if inicio_janela is not None else " (horário a definir na Agenda)")
            detalhe = f"Janela aprovada para {_data_br(data_escolhida)}{faixa_horaria}. OS {numero_os} criada na Agenda."
            msg = f"Janela aprovada. OS {numero_os} criada na Agenda para {_data_br(data_escolhida)}."
        registrar_historico_logistica(sid, usuario, "APROVACAO", detalhe, conn=conn, empresa_id=emp_id)
    aviso = _notificar_decisao(engine, emp_id, row, "foi aprovada", detalhe)
    return True, f"{msg} {aviso}".strip()


def _recusar(engine, emp_id, usuario, row, justificativa):
    sid = int(row["id"])
    urgente = str(row["tipo_solicitacao"]) == "urgente"
    tardia = (not urgente) and _horas_ate_data(_fim_periodo(row)) < LOGISTICA_ANTECEDENCIA_MIN_H
    with engine.connect() as conn:
        ok = conn.execute(text("""
            UPDATE solicitacoes_logistica
            SET status = 'Recusada', aprovado_por = :usr, data_decisao = NOW(),
                justificativa_decisao = :j, recusa_tardia = :t
            WHERE id = :id AND empresa_id = :eid AND status = 'Pendente' RETURNING id
        """), {"usr": str(usuario), "j": justificativa, "t": bool(tardia), "id": sid, "eid": str(emp_id)}).fetchone()
        if not ok:
            conn.rollback()
            return False, "Esta solicitação já foi decidida por outra pessoa."
        if urgente and _val(row, "id_tarefa") is not None:
            conn.execute(text("""
                UPDATE tarefas SET descricao = '[LOGISTICA RECUSOU - veiculo mantido em operacao] ' || COALESCE(descricao, '')
                WHERE id = :t AND empresa_id = :eid
            """), {"t": int(row["id_tarefa"]), "eid": str(emp_id)})
        elif not urgente:
            _atualizar_status_chamado(conn, emp_id, _val(row, "id_chamado"), "Pendente", somente_se="Aguardando Janela")
        detalhe = f"Veículo mantido em operação por decisão logística. Motivo: {justificativa}"
        if tardia:
            detalhe += f" | RECUSA TARDIA (menos de {LOGISTICA_ANTECEDENCIA_MIN_H} h do fim do período): box pode ficar ocioso"
        registrar_historico_logistica(sid, usuario, "RECUSA_LOGISTICA", detalhe, conn=conn, empresa_id=emp_id)
        conn.commit()
    aviso = _notificar_decisao(engine, emp_id, row, "foi recusada" if not urgente else "recebeu uma objeção", detalhe)
    return True, ("Recusa registrada" + (" (marcada como TARDIA)." if tardia else ".") + f" {aviso}").strip()


def _remarcar(engine, emp_id, usuario, row, nova_data, justificativa):
    sid = int(row["id"])
    tardia = _horas_ate_data(_fim_periodo(row)) < LOGISTICA_ANTECEDENCIA_MIN_H
    with engine.connect() as conn:
        ok = conn.execute(text("""
            UPDATE solicitacoes_logistica
            SET status = 'Remarcada', data_contraproposta = :dt, aprovado_por = :usr, data_decisao = NOW(),
                justificativa_decisao = :j, recusa_tardia = :t
            WHERE id = :id AND empresa_id = :eid AND status = 'Pendente' RETURNING id
        """), {"dt": nova_data, "usr": str(usuario), "j": justificativa, "t": bool(tardia),
               "id": sid, "eid": str(emp_id)}).fetchone()
        if not ok:
            conn.rollback()
            return False, "Esta solicitação já foi decidida por outra pessoa."
        ini_s, fim_s = _data_br(row["data_sugerida"]), _data_br(_fim_periodo(row))
        periodo = ini_s if fim_s in ("—", ini_s) else f"{ini_s} a {fim_s}"
        detalhe = f"Nova data sugerida: {_data_br(nova_data)} (período pedido: {periodo}). Motivo: {justificativa}"
        if tardia:
            detalhe += f" | REMARCAÇÃO TARDIA (menos de {LOGISTICA_ANTECEDENCIA_MIN_H} h do fim do período): box pode ficar ocioso"
        registrar_historico_logistica(sid, usuario, "REMARCACAO", detalhe, conn=conn, empresa_id=emp_id)
        conn.commit()
    aviso = _notificar_decisao(engine, emp_id, row, "recebeu uma nova data proposta", detalhe + "\n\nAbra o sistema para aceitar ou cancelar.")
    return True, f"Nova data enviada ao PCM para aceite. {aviso}".strip()


def _aceitar_nova_data(engine, emp_id, usuario, row):
    sid = int(row["id"])
    with engine.connect() as conn:
        ok = conn.execute(text("""
            UPDATE solicitacoes_logistica SET status = 'Aprovada', data_aprovada = data_contraproposta
            WHERE id = :id AND empresa_id = :eid AND status = 'Remarcada' RETURNING id
        """), {"id": sid, "eid": str(emp_id)}).fetchone()
        if not ok:
            conn.rollback()
            return False, "Esta solicitação já foi atualizada por outra pessoa."
        id_tarefa, numero_os = _criar_tarefa_agenda(engine, conn, emp_id, row, row["data_contraproposta"])
        conn.execute(text("UPDATE solicitacoes_logistica SET id_tarefa = :t, numero_os = :n WHERE id = :id"),
                     {"t": id_tarefa, "n": numero_os, "id": sid})
        _atualizar_status_chamado(conn, emp_id, _val(row, "id_chamado"), "Agendado")
        registrar_historico_logistica(
            sid, usuario, "ACEITE_NOVA_DATA",
            f"PCM aceitou a nova data {_data_br(row['data_contraproposta'])}. OS {numero_os} criada na Agenda.",
            conn=conn, empresa_id=emp_id)
        conn.commit()
    texto = f"O PCM aceitou a nova data {_data_br(row['data_contraproposta'])}. OS {numero_os} criada na Agenda."
    aviso = _notificar_aceite(engine, emp_id, row, texto)
    return True, f"Nova data aceita. OS {numero_os} criada na Agenda para {_data_br(row['data_contraproposta'])}. {aviso}".strip()


def _cancelar(engine, emp_id, usuario, row, motivo):
    sid = int(row["id"])
    with engine.connect() as conn:
        ok = conn.execute(text("""
            UPDATE solicitacoes_logistica SET status = 'Cancelada', data_decisao = NOW()
            WHERE id = :id AND empresa_id = :eid AND status IN ('Pendente', 'Remarcada') RETURNING id
        """), {"id": sid, "eid": str(emp_id)}).fetchone()
        if not ok:
            conn.rollback()
            return False, "Esta solicitação já foi atualizada por outra pessoa."
        _atualizar_status_chamado(conn, emp_id, _val(row, "id_chamado"), "Pendente", somente_se="Aguardando Janela")
        registrar_historico_logistica(sid, usuario, "CANCELAMENTO", f"Cancelada pelo solicitante. {motivo}".strip(),
                                      conn=conn, empresa_id=emp_id)
        conn.commit()
    return True, "Solicitação cancelada."


# ------------------------------------- aviso por e-mail -------------------------------------
def _config_smtp():
    """Lê [smtp] dos Secrets (host, port, user, password, from_addr). Sem isso, o aviso fica desativado."""
    try:
        cfg = st.secrets.get("smtp")
        if not cfg:
            return None
        cfg = dict(cfg)
        if not (cfg.get("host") and cfg.get("user") and cfg.get("password")):
            return None
        return cfg
    except Exception:
        return None


def _enviar_email_em_segundo_plano(cfg, destinatarios, assunto, corpo):
    def _tarefa():
        try:
            msg = EmailMessage()
            msg["Subject"] = assunto
            msg["From"] = cfg.get("from_addr") or cfg["user"]
            msg["To"] = ", ".join(destinatarios)
            msg.set_content(corpo)
            porta = int(cfg.get("port", 587))
            if porta == 465:
                with smtplib.SMTP_SSL(cfg["host"], porta, timeout=20) as srv:
                    srv.login(cfg["user"], cfg["password"])
                    srv.send_message(msg)
            else:
                with smtplib.SMTP(cfg["host"], porta, timeout=20) as srv:
                    srv.ehlo()
                    srv.starttls()
                    srv.ehlo()
                    srv.login(cfg["user"], cfg["password"])
                    srv.send_message(msg)
        except Exception:
            pass
    threading.Thread(target=_tarefa, daemon=True).start()


def _avisar_por_email(engine, emp_id, assunto, corpo, perfis=None, logins=None):
    """Envia o aviso sem travar a tela. Nunca levanta erro. Devolve um texto curto de status."""
    try:
        cfg = _config_smtp()
        if cfg is None:
            return ""
        filtros, params = [], {"eid": str(emp_id)}
        if perfis:
            filtros.append("perfil = ANY(:perfis)")
            params["perfis"] = list(perfis)
        if logins:
            filtros.append("LOWER(login) = ANY(:logins)")
            params["logins"] = [str(l).lower() for l in logins]
        if not filtros:
            return ""
        with engine.connect() as conn:
            linhas = conn.execute(text(
                "SELECT email FROM usuarios WHERE empresa_id = :eid AND COALESCE(TRIM(email), '') <> '' AND ("
                + " OR ".join(filtros) + ")"), params).fetchall()
        destinatarios = sorted({str(l[0]).strip().lower() for l in linhas if "@" in str(l[0])})
        if not destinatarios:
            return "📧 Ninguém com e-mail cadastrado para receber o aviso."
        try:
            link = st.secrets.get("app_url")
        except Exception:
            link = None
        if link:
            corpo += f"\n\nAbrir o sistema: {link}"
        _enviar_email_em_segundo_plano(cfg, destinatarios, f"[Updated Yesterday] {assunto}", corpo)
        return f"📧 Aviso por e-mail enviado a {len(destinatarios)} pessoa(s)."
    except Exception:
        return ""


def _quando_texto(d):
    if d.get("tipo") == "urgente":
        return "Hoje (urgente)"
    ini, fim = _data_br(d.get("inicio")), _data_br(d.get("fim"))
    return f"Período sugerido: {ini}" if fim in ("—", ini) else f"Período sugerido: {ini} a {fim}"


def _notificar_novas_solicitacoes(engine, emp_id, usuario, itens):
    """Um único e-mail para a Logística, com todas as solicitações recém-criadas."""
    if not itens:
        return ""
    urgentes = sum(1 for i in itens if i["tipo"] == "urgente")
    if len(itens) == 1:
        i = itens[0]
        assunto = f"{'URGENTE - ' if urgentes else ''}Nova solicitação de janela #{i['sid']} - {i['prefixo']} ({LOGISTICA_TIPOS_TXT[i['tipo']]})"
    else:
        assunto = f"{len(itens)} novas solicitações de janela" + (f" ({urgentes} urgente(s))" if urgentes else "")
    blocos = []
    for i in itens:
        blocos.append(
            f"#{i['sid']} - {LOGISTICA_TIPOS_TXT[i['tipo']]} - Veículo {i['prefixo']}\n"
            f"  {_quando_texto(i)} | Box estimado: {float(i['box']):g} h | Risco: {i['risco']}\n"
            f"  Serviço: {i['descricao']}"
            + (f"\n  Observações técnicas: {i['observacoes']}" if i.get("observacoes") else ""))
    corpo = (f"{usuario} enviou {'uma solicitação' if len(itens) == 1 else str(len(itens)) + ' solicitações'} de janela "
             f"para a Logística:\n\n" + "\n\n".join(blocos)
             + "\n\nAprove uma data dentro do período, sugira outra data ou registre a objeção no sistema.")
    return _avisar_por_email(engine, emp_id, assunto, corpo, perfis=["logistica"])


def _notificar_decisao(engine, emp_id, row, evento, detalhe):
    """Avisa quem criou a solicitação sobre a decisão da Logística."""
    criador = _txt(_val(row, "criado_por"))
    if not criador:
        return ""
    assunto = f"Solicitação de janela #{int(row['id'])} {evento} - {row['prefixo']}"
    corpo = (f"A Logística {evento} a solicitação #{int(row['id'])} "
             f"({LOGISTICA_TIPOS_TXT.get(str(row['tipo_solicitacao']), row['tipo_solicitacao'])}, veículo {row['prefixo']}).\n\n{detalhe}")
    return _avisar_por_email(engine, emp_id, assunto, corpo, logins=[criador])


def _notificar_aceite(engine, emp_id, row, detalhe):
    assunto = f"PCM aceitou a nova data - solicitação #{int(row['id'])} ({row['prefixo']})"
    return _avisar_por_email(engine, emp_id, assunto, detalhe, perfis=["logistica"])


# --------------------------------- ocupação do box (PCM) ---------------------------------
def _horas_da_os(ini, fim, desc):
    def _min(x):
        try:
            h, m = str(x).strip().split(":")[:2]
            return int(h) * 60 + int(m)
        except Exception:
            return None
    a, b = _min(ini), _min(fim)
    if a is not None and b is not None and b > a:
        return (b - a) / 60.0, True
    achado = _re.search(r"Box estimado:\s*([\d.,]+)\s*h", str(desc or ""))
    if achado:
        try:
            return float(achado.group(1).replace(",", ".")), True
        except Exception:
            pass
    return 0.0, False


@st.cache_data(ttl=30, show_spinner=False)
def _ocupacao_box(emp_id, inicio_iso, fim_iso):
    df = pd.read_sql(text("""
        SELECT data, inicio_disp, fim_disp, descricao FROM tarefas
        WHERE empresa_id = :eid AND data >= :ini AND data <= :fim AND COALESCE(realizado, FALSE) = FALSE
    """), get_engine(), params={"eid": str(emp_id), "ini": inicio_iso, "fim": fim_iso})
    saida = {}
    for _, r in df.iterrows():
        horas, tem = _horas_da_os(r["inicio_disp"], r["fim_disp"], r["descricao"])
        dia = str(r["data"])[:10]
        n, h, sem = saida.get(dia, (0, 0.0, 0))
        saida[dia] = (n + 1, h + horas, sem + (0 if tem else 1))
    return saida


def _mostrar_ocupacao_box(emp_id, inicio, fim):
    """Mostra ao PCM quantas OS e horas de box já existem em cada dia do período."""
    if emp_id is None or not inicio or not fim:
        return
    try:
        total_dias = (fim - inicio).days + 1
        fim_vis = fim if total_dias <= 31 else inicio + timedelta(days=30)
        dados = _ocupacao_box(str(emp_id), str(inicio), str(fim_vis))
        nomes = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
        linhas = ["| Dia | OS agendadas | Horas de box |", "|---|---:|---:|"]
        tot_os, tot_h, sem_total = 0, 0.0, 0
        for k in range((fim_vis - inicio).days + 1):
            d = inicio + timedelta(days=k)
            n, h, sem = dados.get(str(d), (0, 0.0, 0))
            tot_os, tot_h, sem_total = tot_os + n, tot_h + h, sem_total + sem
            if n:
                nota = f" (+{sem} OS sem horário)" if sem else ""
                linhas.append(f"| {nomes[d.weekday()]} {d.strftime('%d/%m')} | {n} | {h:g} h{nota} |")
            else:
                linhas.append(f"| {nomes[d.weekday()]} {d.strftime('%d/%m')} | 0 | livre |")
        st.markdown("**📊 Ocupação do box no período** (OS já agendadas e não concluídas)")
        st.markdown("\n".join(linhas))
        extra = " Mostrando os 31 primeiros dias." if total_dias > 31 else ""
        st.caption(f"Total no período: {tot_os} OS · {tot_h:g} h. OS sem horário definido não somam horas.{extra}")
    except Exception:
        pass


def _resumo_janela(chave, tipo_padrao):
    """Resumo de uma linha da caixinha (lê o que já foi escolhido nos campos)."""
    if not st.session_state.get(f"{chave}_on", True):
        return "sem solicitação · OS direto na Agenda"
    tipo = st.session_state.get(f"{chave}_tipo", tipo_padrao)
    box = st.session_state.get(f"{chave}_box", 4.0)
    if tipo == "urgente":
        return f"{LOGISTICA_TIPOS_TXT.get(tipo, tipo)} · hoje · {float(box):g} h"
    per = st.session_state.get(f"{chave}_periodo")
    if isinstance(per, (list, tuple)) and len(per) == 2:
        quando = f"{_data_br(per[0])} a {_data_br(per[1])}"
    elif isinstance(per, (list, tuple)) and len(per) == 1:
        quando = _data_br(per[0])
    else:
        quando = "período padrão (próximos 7 dias)"
    return f"{LOGISTICA_TIPOS_TXT.get(tipo, tipo)} · {quando} · {float(box):g} h"


def _resumo_spec(spec):
    """Resumo de uma linha de uma janela já especificada."""
    tipo = spec.get("tipo")
    if tipo == "urgente":
        quando = "hoje"
    elif spec.get("inicio") and spec.get("fim") and spec["inicio"] != spec["fim"]:
        quando = f"{_data_br(spec['inicio'])} a {_data_br(spec['fim'])}"
    else:
        quando = _data_br(spec.get("inicio"))
    return f"{LOGISTICA_TIPOS_TXT.get(tipo, tipo)} · {quando} · {float(spec.get('box', 0)):g} h"


def _aplicar_a_todos_cb(ids):
    tipo = st.session_state.get("jan_todos_tipo")
    box = st.session_state.get("jan_todos_box", 4.0)
    per = st.session_state.get("jan_todos_periodo")
    for cid in ids:
        ch = f"jan_cham_{cid}"
        if tipo:
            st.session_state[f"{ch}_tipo"] = tipo
        st.session_state[f"{ch}_box"] = float(box)
        if isinstance(per, (list, tuple)) and len(per) == 2:
            st.session_state[f"{ch}_periodo"] = tuple(per)


def _precarregar_janela(chave, spec, tipo_padrao):
    """Reabre a caixa com o que já foi especificado antes."""
    if f"{chave}_tipo" in st.session_state:
        return
    st.session_state[f"{chave}_tipo"] = spec.get("tipo", tipo_padrao)
    st.session_state[f"{chave}_risco"] = spec.get("risco", "Moderado")
    st.session_state[f"{chave}_box"] = float(spec.get("box", 4.0))
    if spec.get("inicio") and spec.get("fim"):
        st.session_state[f"{chave}_periodo"] = (spec["inicio"], spec["fim"])
    st.session_state[f"{chave}_servico"] = spec.get("descricao", "")
    st.session_state[f"{chave}_obs"] = spec.get("observacoes", "")


_dialog_streamlit = getattr(st, "dialog", None) or getattr(st, "experimental_dialog", None)
if _dialog_streamlit is None:          # Streamlit antigo: sem balão, a função roda direto na página
    def _dialog_streamlit(*args, **kwargs):
        return lambda f: f


@_dialog_streamlit("🚛 Especificar janela à Logística", width="large")
def _dialogo_especificar_janela(chamados, emp_id):
    """Balão flutuante: define a janela de cada chamado marcado com OK."""
    janelas = st.session_state.setdefault("janelas_chamados", {})
    tipos = list(LOGISTICA_TIPOS)
    st.caption("A OS só entra na Agenda quando a Logística definir a data (a Parada urgente entra hoje). "
               "Chamados sem janela usam a data da tabela.")
    ids = [c["id"] for c in chamados]
    if len(chamados) > 1:
        with st.expander("⚡ Aplicar a todos"):
            ca, cb = st.columns(2)
            hoje = datetime.now().date()
            with ca:
                st.selectbox("Tipo de solicitação", tipos, index=tipos.index("intervencao_programada"),
                             format_func=_rotulo_tipo, key="jan_todos_tipo")
                st.number_input("Tempo estimado de box (horas)", min_value=0.5, max_value=2400.0, value=4.0, step=0.5,
                                key="jan_todos_box")
            with cb:
                st.date_input("Período sugerido (início e fim)", value=(hoje + timedelta(days=1), hoje + timedelta(days=7)),
                              min_value=hoje, format="DD/MM/YYYY", key="jan_todos_periodo")
            st.button("Aplicar a todos", key="jan_todos_aplicar", on_click=_aplicar_a_todos_cb, args=(ids,),
                      use_container_width=True)
    coletados = {}
    for c in chamados:
        cid = c["id"]
        chave = f"jan_cham_{cid}"
        tipo_padrao = "preventiva" if c.get("tipo_os") == "Preventiva" else "intervencao_programada"
        if cid in janelas:
            _precarregar_janela(chave, janelas[cid], tipo_padrao)
        with st.expander(f"🚛 {c['prefixo']} · chamado #{cid} — {_resumo_janela(chave, tipo_padrao)}",
                         expanded=(len(chamados) == 1)):
            incluir = st.checkbox("Incluir solicitação de janela (desmarque para usar a data da tabela)",
                                  value=True, key=f"{chave}_on")
            if incluir:
                st.session_state.setdefault(f"{chave}_tipo", tipo_padrao)
                tipo = st.selectbox("Tipo de solicitação", tipos, format_func=_rotulo_tipo, key=f"{chave}_tipo")
                campos = _campos_janela(chave, tipo, servico_padrao=c.get("descricao", ""), emp_id=emp_id)
                coletados[cid] = {"tipo": tipo, **campos}
    if st.button("✅ Confirmar janela(s)", type="primary", use_container_width=True, key="jan_confirmar"):
        erro = None
        for cid, j in coletados.items():
            if not j["descricao"]:
                erro = f"Informe o serviço a executar no chamado #{cid}."
            elif j["tipo"] != "urgente" and not j["inicio"]:
                erro = f"Informe o período sugerido (início e fim) no chamado #{cid}."
        if erro:
            st.warning(erro)
        else:
            for c in chamados:
                janelas.pop(c["id"], None)
            janelas.update(coletados)
            st.rerun()


# ------------------------------------------ telas ------------------------------------------
def _msg_flash():
    msg = st.session_state.pop("_logistica_msg", None)
    if msg:
        (st.success if msg[0] == "ok" else st.warning)(msg[1])


def _finalizar_acao(resultado):
    ok, msg = resultado
    st.session_state["_logistica_msg"] = ("ok" if ok else "aviso", msg)
    _ocupacao_box.clear()
    st.rerun()


def _campos_janela(chave, tipo, servico_padrao="", emp_id=None):
    """Campos da solicitação de janela (usados na aba e na aprovação de chamados)."""
    hoje = datetime.now().date()
    c1, c2 = st.columns(2)
    with c1:
        st.session_state.setdefault(f"{chave}_risco", "Moderado")
        risco = st.selectbox("Risco operacional", LOGISTICA_RISCOS, key=f"{chave}_risco")
        st.session_state.setdefault(f"{chave}_box", 4.0)
        box = st.number_input("Tempo estimado de box (horas)", min_value=0.5, max_value=2400.0, step=0.5,
                              key=f"{chave}_box")
    inicio = fim = None
    with c2:
        if tipo == "urgente":
            st.info("🚨 A OS entra direto na Agenda hoje e a Logística é avisada.")
        else:
            st.session_state.setdefault(f"{chave}_periodo", (hoje + timedelta(days=1), hoje + timedelta(days=7)))
            periodo = st.date_input("Período sugerido (início e fim)", min_value=hoje, format="DD/MM/YYYY",
                                    key=f"{chave}_periodo",
                                    help="A Logística escolhe uma data dentro deste período ou sugere outra.")
            if isinstance(periodo, (list, tuple)):
                if len(periodo) == 2:
                    inicio, fim = periodo
                elif len(periodo) == 1:
                    inicio = fim = periodo[0]
            else:
                inicio = fim = periodo
    if tipo != "urgente":
        col_ocupacao, col_detalhes = st.columns([1, 1], gap="medium")
        with col_ocupacao:
            _mostrar_ocupacao_box(emp_id, inicio, fim)
    else:
        col_detalhes = st.container()
    with col_detalhes:
        st.session_state.setdefault(f"{chave}_servico", servico_padrao)
        servico = st.text_input("Serviço a executar", key=f"{chave}_servico",
                                placeholder="Ex.: troca do para-brisa / revisão de 250 h")
        obs = st.text_area("Observações técnicas", key=f"{chave}_obs",
                           placeholder="Ex.: evitar perda de garantia, risco de quebra em campo...")
    return {"risco": risco, "box": box, "inicio": inicio, "fim": fim, "descricao": servico.strip(),
            "observacoes": obs.strip()}


def _preencher_solicitacao_preventiva():
    """Transfere o plano selecionado no sino para o formulário de janelas."""
    item = st.session_state.pop("_preventiva_para_logistica", None)
    if not item:
        return
    versao = st.session_state.get("log_nova_ver", 0)
    chave = f"log_nova_{versao}"
    st.session_state[f"{chave}_tipo_sel"] = "preventiva"
    st.session_state[f"{chave}_prefixo"] = str(item["prefixo"])
    st.session_state[f"{chave}_servico"] = f"Plano preventivo: {item['plano']}"
    st.session_state[f"{chave}_obs"] = f"Critério: {item['criterio']}. {item['saldo_texto']}."
    st.session_state[f"{chave}_risco"] = "Moderado"
    st.session_state[f"{chave}_box"] = 4.0
    st.info(f"🔧 Plano **{item['plano']}** do veículo **{item['prefixo']}** carregado. "
            "Revise o período e o tempo de box antes de enviar à Logística.")


def _secao_nova_solicitacao(engine, emp_id, usuario_ativo):
    _preencher_solicitacao_preventiva()
    st.markdown("#### ➕ Nova solicitação de janela")
    st.caption("🚨 **Urgente:** a OS entra direto na Agenda e a Logística confirma ciência ou registra objeção.  "
               "🛠️🔧🏗️ **Preventiva, Intervenção programada e Reforma:** você sugere um período e a Logística "
               "escolhe uma data dentro dele ou sugere outra. A tabela de ocupação ajuda a escolher o período.")
    prefixos = _listar_prefixos(engine, emp_id)
    ver = st.session_state.get("log_nova_ver", 0)
    chave = f"log_nova_{ver}"
    tipo = st.selectbox("Tipo de solicitação", list(LOGISTICA_TIPOS), format_func=_rotulo_tipo, key=f"{chave}_tipo_sel")
    if prefixos:
        prefixo = st.selectbox("Veículo", prefixos, index=None, placeholder="Selecione o veículo", key=f"{chave}_prefixo")
    else:
        prefixo = st.text_input("Veículo (prefixo)", key=f"{chave}_prefixo")
    campos = _campos_janela(chave, tipo, emp_id=emp_id)
    if st.button("📨 Enviar à Logística", type="primary", use_container_width=True, key=f"{chave}_enviar"):
        prefixo = str(prefixo or "").strip()
        if not prefixo:
            st.warning("Informe o veículo.")
        elif not campos["descricao"]:
            st.warning("Informe o serviço a executar.")
        elif tipo != "urgente" and not campos["inicio"]:
            st.warning("Informe o período sugerido (início e fim).")
        else:
            try:
                dados = {"tipo": tipo, "prefixo": prefixo, **campos}
                with engine.connect() as conn:
                    sid = _criar_solicitacao(engine, conn, emp_id, usuario_ativo, dados)
                    conn.commit()
                aviso = _notificar_novas_solicitacoes(engine, emp_id, usuario_ativo, [{**dados, "sid": sid}])
                st.session_state["_logistica_msg"] = ("ok", f"Solicitação #{sid} enviada à Logística. {aviso}".strip())
                st.session_state["_logistica_ir_para"] = "📥 Em andamento"
                st.session_state["log_nova_ver"] = ver + 1
                st.cache_data.clear()
                st.rerun()
            except Exception as e:
                st.error(f"Não foi possível registrar a solicitação: {e}")


def _cartao_solicitacao(row):
    tipo = str(row["tipo_solicitacao"])
    icone = LOGISTICA_STATUS_ICONE.get(str(row["status"]), "⚪")
    st.markdown(f"**{icone} #{int(row['id'])} · {_rotulo_tipo(tipo)} · Veículo {row['prefixo']}** — {row['status']}")
    box = f"{float(row['tempo_box_horas']):g} h" if _val(row, "tempo_box_horas") is not None else "—"
    ini, fim = row["data_sugerida"], _fim_periodo(row)
    if tipo == "urgente":
        quando = f"Hoje ({_data_br(ini)})"
    elif _data_br(ini) == _data_br(fim):
        quando = f"Data sugerida: {_data_br(ini)}"
    else:
        quando = f"Período sugerido: {_data_br(ini)} a {_data_br(fim)}"
    origem = f" · Origem: chamado #{int(row['id_chamado'])}" if _val(row, "id_chamado") is not None else ""
    st.caption(f"Risco: {row['risco_operacional']} · {quando} · Box estimado: {box} · "
               f"Solicitante: {row['criado_por']} · Criada em {_data_br(row['data_criacao'])}{origem}")
    if _txt(row.get("descricao")):
        st.write(f"**Serviço:** {_txt(row.get('descricao'))}")
    if _txt(row.get("justificativa")):
        st.write(f"**Observações técnicas:** {_txt(row.get('justificativa'))}")
    if str(row["status"]) == "Remarcada":
        extra = " ⚠️ remarcação tardia" if _flag(row.get("recusa_tardia")) else ""
        st.info(f"📅 A Logística propôs **{_data_br(row['data_contraproposta'])}** (fora do período pedido){extra}. "
                f"Motivo: {_txt(row.get('justificativa_decisao'), '—')}  \nO PCM precisa **aceitar a nova data** para a OS entrar na Agenda.")


def _acoes_logistica(engine, emp_id, usuario_ativo, row):
    sid = int(row["id"])
    urgente = str(row["tipo_solicitacao"]) == "urgente"
    hoje = datetime.now().date()
    if urgente:
        if st.button("✅ Ciente — liberar veículo", key=f"log_apr_{sid}", type="primary", use_container_width=True):
            _finalizar_acao(_aprovar(engine, emp_id, usuario_ativo, row))
    else:
        ini = max(_como_data(row["data_sugerida"]), hoje)
        fim = max(_como_data(_fim_periodo(row)), ini)
        with st.expander("📅 Definir a data da janela", expanded=True):
            st.caption(f"Período pedido pelo PCM: {_data_br(ini)} a {_data_br(fim)}. "
                       "Data dentro do período: a OS entra direto na Agenda. Data fora do período: o PCM precisa aceitar.")
            data_esc = st.date_input("Data da janela", value=ini, min_value=hoje, format="DD/MM/YYYY", key=f"log_apr_dt_{sid}")
            st.caption("Horário da janela (opcional). Se não informado, poderá ser definido depois na Agenda Principal.")
            marcar_horario = st.checkbox("Definir horário agora", key=f"log_habilitar_horario_{sid}")
            hora_inicio = hora_fim = None
            if marcar_horario:
                h1, h2 = st.columns(2)
                hora_inicio = h1.time_input("Início da janela", value=time(8, 0), step=900, key=f"log_inicio_{sid}")
                hora_fim = h2.time_input("Fim da janela", value=time(10, 0), step=900, key=f"log_fim_{sid}")
            dentro = ini <= data_esc <= fim
            motivo = ""
            if dentro:
                st.success("✅ Dentro do período: vai direto para a Agenda.")
                rotulo = "Aprovar nesta data"
            else:
                st.warning("⚠️ Fora do período: será enviada ao PCM para aceite. Os horários poderão ser definidos na Agenda após o aceite.")
                if _horas_ate_data(_fim_periodo(row)) < LOGISTICA_ANTECEDENCIA_MIN_H:
                    st.warning(f"Faltam menos de {LOGISTICA_ANTECEDENCIA_MIN_H} h para o fim do período: será registrada como **remarcação tardia**.")
                motivo = st.text_area("Motivo (obrigatório)", key=f"log_rem_j_{sid}")
                rotulo = "Enviar nova data ao PCM"
            if st.button(rotulo, key=f"log_apr_{sid}", type="primary", use_container_width=True):
                if dentro:
                    _finalizar_acao(_aprovar(engine, emp_id, usuario_ativo, row, data_esc, hora_inicio, hora_fim))
                elif not motivo.strip():
                    st.warning("Informe o motivo da nova data.")
                else:
                    _finalizar_acao(_remarcar(engine, emp_id, usuario_ativo, row, data_esc, motivo.strip()))
    aviso_tardio = (not urgente) and _horas_ate_data(_fim_periodo(row)) < LOGISTICA_ANTECEDENCIA_MIN_H
    with st.expander("⛔ Registrar objeção (veículo segue em operação)" if urgente else "❌ Recusar a solicitação"):
        if aviso_tardio:
            st.warning(f"Faltam menos de {LOGISTICA_ANTECEDENCIA_MIN_H} h para o fim do período. Recusar agora será registrado como "
                       "**recusa tardia** (o box pode ficar ocioso).")
        j = st.text_area("Justificativa (obrigatória)", key=f"log_rec_j_{sid}")
        if st.button("Confirmar recusa", key=f"log_rec_b_{sid}", use_container_width=True):
            if not j.strip():
                st.warning("Informe a justificativa: ela fica registrada como respaldo.")
            else:
                _finalizar_acao(_recusar(engine, emp_id, usuario_ativo, row, j.strip()))


def _acoes_pcm(engine, emp_id, usuario_ativo, row):
    sid = int(row["id"])
    c1, c2 = st.columns(2)
    if str(row["status"]) == "Remarcada":
        with c1:
            if st.button("✅ Aceitar nova data", key=f"log_ace_{sid}", type="primary", use_container_width=True):
                _finalizar_acao(_aceitar_nova_data(engine, emp_id, usuario_ativo, row))
    with c2:
        if st.button("🚫 Cancelar solicitação", key=f"log_can_{sid}", use_container_width=True):
            _finalizar_acao(_cancelar(engine, emp_id, usuario_ativo, row, ""))


def _secao_em_andamento(engine, emp_id, usuario_ativo, pode_criar, pode_decidir):
    df = pd.read_sql(text("""
        SELECT * FROM solicitacoes_logistica
        WHERE empresa_id = :eid AND status IN ('Pendente', 'Remarcada')
        ORDER BY (tipo_solicitacao = 'urgente') DESC, id DESC
    """), engine, params={"eid": str(emp_id)})
    m1, m2, m3 = st.columns(3)
    m1.metric("Aguardando a Logística", int((df["status"] == "Pendente").sum()) if not df.empty else 0)
    m2.metric("Aguardando aceite do PCM", int((df["status"] == "Remarcada").sum()) if not df.empty else 0)
    m3.metric("Urgentes abertas", int(((df["tipo_solicitacao"] == "urgente") & (df["status"] == "Pendente")).sum()) if not df.empty else 0)
    if df.empty:
        st.info("Nenhuma solicitação em andamento.")
        return
    for _, row in df.iterrows():
        with st.container(border=True):
            _cartao_solicitacao(row)
            if str(row["status"]) == "Pendente" and pode_decidir:
                _acoes_logistica(engine, emp_id, usuario_ativo, row)
            elif pode_criar:
                _acoes_pcm(engine, emp_id, usuario_ativo, row)
            else:
                st.caption("Aguardando a outra parte.")


def _secao_historico(engine, emp_id):
    df = pd.read_sql(text("""
        SELECT id, data_criacao, tipo_solicitacao, prefixo, risco_operacional, data_sugerida, data_sugerida_fim,
               data_contraproposta, data_aprovada, tempo_box_horas, status, recusa_tardia, criado_por, aprovado_por,
               data_decisao, descricao, justificativa, justificativa_decisao, id_chamado
        FROM solicitacoes_logistica WHERE empresa_id = :eid ORDER BY id DESC LIMIT 500
    """), engine, params={"eid": str(emp_id)})
    if df.empty:
        st.info("Ainda não há solicitações registradas.")
        return
    df["tempo_box_horas"] = pd.to_numeric(df["tempo_box_horas"], errors="coerce")
    tardias = df[df["recusa_tardia"].fillna(False).astype(bool)]
    horas_ociosas = float(tardias["tempo_box_horas"].fillna(0).sum())
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Solicitações", len(df))
    k2.metric("Aprovadas", int((df["status"] == "Aprovada").sum()))
    k3.metric("Recusadas / remarcadas", int(df["status"].isin(["Recusada", "Remarcada"]).sum()))
    k4.metric("Box ocioso por decisão tardia", f"{horas_ociosas:g} h",
              help=f"Recusas/remarcações com menos de {LOGISTICA_ANTECEDENCIA_MIN_H} h do fim do período sugerido.")
    filtro = st.selectbox("Filtrar por status", ["Todos"] + list(LOGISTICA_STATUS_ICONE), key="log_filtro_status")
    dfv = df if filtro == "Todos" else df[df["status"] == filtro]

    def _periodo(r):
        ini, fim = _data_br(r["data_sugerida"]), _data_br(r["data_sugerida_fim"])
        return ini if fim in ("—", ini) else f"{ini} a {fim}"

    exibir = pd.DataFrame({
        "#": dfv["id"], "Criada em": dfv["data_criacao"].apply(_data_br),
        "Tipo": dfv["tipo_solicitacao"].map(LOGISTICA_TIPOS_TXT).fillna(dfv["tipo_solicitacao"]),
        "Veículo": dfv["prefixo"], "Chamado": dfv["id_chamado"], "Risco": dfv["risco_operacional"],
        "Período sugerido": dfv.apply(_periodo, axis=1), "Nova data (Logística)": dfv["data_contraproposta"].apply(_data_br),
        "Data aprovada": dfv["data_aprovada"].apply(_data_br), "Box (h)": dfv["tempo_box_horas"],
        "Status": dfv["status"], "Decisão tardia": dfv["recusa_tardia"].fillna(False).map({True: "Sim", False: ""}),
        "Solicitante": dfv["criado_por"], "Decidido por": dfv["aprovado_por"], "Decisão em": dfv["data_decisao"].apply(_data_br),
        "Motivo da decisão": dfv["justificativa_decisao"],
    })
    st.dataframe(exibir, hide_index=True, use_container_width=True)
    st.download_button("⬇️ Baixar histórico (CSV)", exibir.to_csv(index=False).encode("utf-8-sig"),
                       file_name="solicitacoes_janelas.csv", mime="text/csv")
    st.divider()
    st.markdown("#### 📜 Linha do tempo (respaldo)")
    opcoes = {int(r["id"]): f"#{int(r['id'])} · {r['prefixo']} · {r['status']}" for _, r in dfv.iterrows()}
    if opcoes:
        sel = st.selectbox("Solicitação", list(opcoes), format_func=lambda k: opcoes[k], key="log_sel_timeline")
        dfh = pd.read_sql(text("""
            SELECT data_evento, usuario, acao, detalhe FROM historico_logistica
            WHERE solicitacao_id = :sid AND (empresa_id = :eid OR empresa_id IS NULL) ORDER BY id
        """), engine, params={"sid": int(sel), "eid": str(emp_id)})
        dfh["data_evento"] = pd.to_datetime(dfh["data_evento"]).dt.strftime("%d/%m/%Y %H:%M")
        dfh.columns = ["Data/hora", "Usuário", "Evento", "Detalhe"]
        st.dataframe(dfh, hide_index=True, use_container_width=True)


def _meu_email(engine, emp_id, usuario_ativo):
    with st.expander("📧 Meu e-mail para avisos"):
        if _config_smtp() is None:
            st.caption("Avisos por e-mail desativados: falta configurar a seção [smtp] nos Secrets do app.")
        try:
            with engine.connect() as conn:
                atual = conn.execute(text("SELECT email FROM usuarios WHERE LOWER(login) = LOWER(:l) AND empresa_id = :eid"),
                                     {"l": str(usuario_ativo), "eid": str(emp_id)}).scalar()
        except Exception:
            atual = None
        novo = st.text_input("E-mail", value=_txt(atual), key="log_meu_email", placeholder="nome@empresa.com.br")
        st.caption("A Logística recebe um aviso a cada nova solicitação; o PCM recebe quando a Logística decide.")
        if st.button("Salvar e-mail", key="log_meu_email_salvar"):
            valor = novo.strip().lower()
            if valor and not _re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", valor):
                st.warning("Informe um e-mail válido.")
            else:
                with engine.connect() as conn:
                    conn.execute(text("UPDATE usuarios SET email = :e WHERE LOWER(login) = LOWER(:l) AND empresa_id = :eid"),
                                 {"e": valor or None, "l": str(usuario_ativo), "eid": str(emp_id)})
                    conn.commit()
                st.success("E-mail salvo.")


def pagina_solicitacoes_logistica(engine, emp_id, usuario_ativo, perfil):
    pode_criar = perfil in PERFIS_PCM
    pode_decidir = perfil in PERFIS_DECISAO_LOGISTICA
    st.subheader("🚛 Solicitações de Janelas")
    st.caption("PCM e Logística alinham as janelas de parada dos veículos. Toda decisão fica registrada com usuário, data e hora.")
    try:
        _iniciar_logistica_uma_vez()
    except Exception as e:
        st.error(f"Não foi possível preparar as tabelas de janelas: {e}")
        return
    _msg_flash()
    if pode_criar:
        aguardando = contar_pendencias_logistica(engine, emp_id, perfil)
        if aguardando:
            st.warning(f"📅 {aguardando} solicitação(ões) com data fora do período proposta pela Logística aguardando o seu aceite. "
                       "Abra **📥 Em andamento** e clique em **Aceitar nova data** para a OS entrar na Agenda.")
    _meu_email(engine, emp_id, usuario_ativo)
    secoes = (["➕ Nova solicitação"] if pode_criar else []) + ["📥 Em andamento", "📜 Histórico e respaldo"]
    destino = st.session_state.pop("_logistica_ir_para", None)
    if destino in secoes:
        st.session_state["logistica_secao"] = destino
    if st.session_state.get("logistica_secao") not in secoes:
        st.session_state["logistica_secao"] = secoes[0] if not pode_criar else secoes[1]
    secao = st.radio("Seção", secoes, horizontal=True, key="logistica_secao", label_visibility="collapsed")
    if secao == "➕ Nova solicitação":
        _secao_nova_solicitacao(engine, emp_id, usuario_ativo)
    elif secao == "📥 Em andamento":
        _secao_em_andamento(engine, emp_id, usuario_ativo, pode_criar, pode_decidir)
    else:
        _secao_historico(engine, emp_id)


def contar_pendencias_logistica(engine, emp_id, perfil):
    """Quantidade de itens que exigem ação do perfil (sino do cabeçalho)."""
    try:
        if perfil in ("logistica",):
            status = "Pendente"
        elif perfil in PERFIS_PCM:
            status = "Remarcada"
        else:
            return 0
        with engine.connect() as conn:
            return int(conn.execute(text("SELECT COUNT(*) FROM solicitacoes_logistica WHERE status = :s AND empresa_id = :eid"),
                                    {"s": status, "eid": str(emp_id)}).scalar() or 0)
    except Exception:
        return 0


def _para_time(valor):
    """'HH:MM' (ou 800, 8:30, 08:30:00) -> datetime.time, para o campo de hora do editor."""
    if isinstance(valor, time):
        return valor.replace(second=0, microsecond=0)
    try:
        if valor is None or pd.isna(valor):
            return time(0, 0)
    except Exception:
        pass
    txt = str(valor).strip()
    achado = _re.match(r"^(\d{1,2}):?(\d{2})", txt)
    if achado and int(achado.group(1)) < 24 and int(achado.group(2)) < 60:
        return time(int(achado.group(1)), int(achado.group(2)))
    digitos = "".join(ch for ch in txt if ch.isdigit())
    if len(digitos) in (1, 2) and int(digitos) < 24:
        return time(int(digitos), 0)
    return time(0, 0)


FILTROS_PERSISTENTES = ("dt_filter", "filtro_agenda_area", "filtro_agenda_turno",
                        "log_filtro_status", "log_sel_timeline", "logistica_secao")


def _sincronizar_filtros():
    """O Streamlit apaga o estado de um filtro quando a aba muda; aqui o valor é guardado e devolvido ao voltar."""
    salvos = st.session_state.setdefault("_filtros_salvos", {})
    for chave in FILTROS_PERSISTENTES:
        if chave in st.session_state:
            salvos[chave] = st.session_state[chave]
        elif chave in salvos:
            st.session_state[chave] = salvos[chave]


def _hora_para_texto(valor):
    t = _para_time(valor)
    return f"{t.hour:02d}:{t.minute:02d}"


def _coluna_hora(rotulo):
    """Campo de hora com os dois pontos fixos: digitar 0830 vira 08:30."""
    return st.column_config.TimeColumn(rotulo, format="HH:mm", step=60)


COR_BRONZE = "#4A3C31"  
COR_OURO = "#C5A059"    
COR_CHAPA = "#F7F5F0"   
COR_TEXTO = "#231F20"   

ORDEM_AREAS = ["Motorista", "Borracharia", "Mecânica", "Elétrica", "Chapeamento", "Limpeza"]
LISTA_TURNOS = ["Não definido", "Dia", "Noite"]
LISTA_TIPOS_OS = ["Preventiva", "Corretiva", "Preditiva", "Checklist", "Abastecimento", "Intervenção programada", "Limpeza"]

# --- FUNÇÃO PARA PUXAR O TOPO PARA CIMA (ELIMINA O ESPAÇO VAZIO) ---
def puxar_topo_para_cima():
    components.html("""
        <script>
            const doc = window.parent.document;
            const target = doc.querySelector('.main .block-container');
            if (target) {
                target.style.paddingTop = '0px';
                target.style.marginTop = '0px';
            }
            const header = doc.querySelector('header[data-testid="stHeader"]');
            if (header) {
                header.style.minHeight = '30px';
                header.style.height = '30px';
            }
        </script>
    """, height=0)

# --- MÓDULO DE SEGURANÇA AVANÇADA (PBKDF2-HMAC-SHA256 COM SALT) ---
def gerar_hash_senha(senha_pura: str) -> str:
    salt = secrets.token_hex(16)
    kdf = hashlib.pbkdf2_hmac('sha256', senha_pura.encode('utf-8'), salt.encode('utf-8'), 120000).hex()
    return f"pbkdf2_sha256$120000${salt}${kdf}"

def verificar_senha(senha_pura: str, hash_armazenado: str) -> bool:
    if not hash_armazenado: return False
    if hash_armazenado.startswith("pbkdf2_sha256$"):
        try:
            _, iteracoes, salt, hash_esperado = hash_armazenado.split("$", 3)
            kdf = hashlib.pbkdf2_hmac('sha256', senha_pura.encode('utf-8'), salt.encode('utf-8'), int(iteracoes)).hex()
            return secrets.compare_digest(kdf, hash_esperado)
        except Exception:
            return False
    if "$" in hash_armazenado:
        try:
            salt, hash_esperado = hash_armazenado.split("$", 1)
            hash_calculado = hashlib.sha256((salt + senha_pura).encode('utf-8')).hexdigest()
            return secrets.compare_digest(hash_calculado, hash_esperado)
        except Exception:
            return False
    return secrets.compare_digest(senha_pura, hash_armazenado)

# --- INTEGRAÇÃO LLAMA 3 VIA GROQ + LANGCHAIN + BUSCA WEB ---
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from duckduckgo_search import DDGS

def formatar_acao_infinitivo(texto_bruto):
    txt = texto_bruto.strip()
    substituicoes = [
        (r"(?i)^foi realizada a troca d[eo]s?\s*", "Realizar a troca do "),
        (r"(?i)^foi realizada a?\s*", "Realizar "),
        (r"(?i)^foi feito a?\s*", "Efetuar "),
        (r"(?i)^foi trocado a?\s*", "Trocar "),
        (r"(?i)^foi identificado que\s*", "Verificar "),
        (r"(?i)^foi constatado que\s*", "Inspecionar "),
        (r"(?i)^trocar\s*", "Trocar "),
        (r"(?i)^realizada a?\s*", "Realizar "),
    ]
    for padrao, subst in substituicoes:
        if re.search(padrao, txt):
            txt = re.sub(padrao, subst, txt).strip()
            break
    if txt.lower().startswith("foi "):
        txt = "Verificar " + txt[4:]
    return txt.rstrip('.')
    
# --- 1. CONFIGURAÇÕES E ESTILOS ---
NOME_SISTEMA = "Updated Yesterday"
SLOGAN = "Nós não dependemos de sorte.<br>Planejamento é o que nos move."
# Nova URL da imagem de fundo atualizada

# --- TEMA CLARO / ESCURO (paleta Updated Yesterday) ---
TEMAS = {
    "claro": {
        "scheme": "light",
        "bg": "#F7F5F0", "surface": "#FFFFFF", "surface2": "#FBF8F3",
        "text": "#231F20", "muted": "#4A3C31",
        "border": "#9B783E", "line": "#E2D9CB", "accent": "#C5A059",
        "input_bg": "#FFFFFF", "input_text": "#231F20", "placeholder": "#6B5A4B",
        "link": "#7A5A1E",
        "btn_bg": "#E3C684", "btn_text": "#231F20", "btn_hover": "#D1B473",
        "sec_bg": "#FFFFFF", "sec_text": "#231F20",
        "info_bg": "#FBF8F3", "info_text": "#231F20", "info_bd": "#9B783E",
        "ok_bg": "#C8E6C9", "ok_text": "#231F20", "ok_bd": "#2E7D32",
        "warn_bg": "#F4E8D1", "warn_text": "#231F20", "warn_bd": "#9B783E",
        "err_bg": "#FFCDD2", "err_text": "#231F20", "err_bd": "#B71C1C",
    },
    "escuro": {
        "scheme": "dark",
        "bg": "#1F1915", "surface": "#2D241E", "surface2": "#3B2E25",
        "text": "#F0EDE6", "muted": "#D9CFC2",
        "border": "#C5A059", "line": "#4A3C31", "accent": "#C5A059",
        "input_bg": "#1F1915", "input_text": "#F7F5F0", "placeholder": "#BFB2A3",
        "link": "#E3C684",
        "btn_bg": "#E3C684", "btn_text": "#231F20", "btn_hover": "#D1B473",
        "sec_bg": "#3B2E25", "sec_text": "#F0EDE6",
        "info_bg": "#2D241E", "info_text": "#F0EDE6", "info_bd": "#C5A059",
        "ok_bg": "#1F3A25", "ok_text": "#E8F5E9", "ok_bd": "#81C784",
        "warn_bg": "#3B2E25", "warn_text": "#F4E8D1", "warn_bd": "#E3C684",
        "err_bg": "#4A1F1F", "err_text": "#FFCDD2", "err_bd": "#EF9A9A",
    },
}

if "tema" not in st.session_state:
    _tema_url = None
    try:
        _tema_url = st.query_params.get("tema")
    except Exception:
        pass
    st.session_state["tema"] = _tema_url if _tema_url in ("claro", "escuro") else "claro"
TK = TEMAS[st.session_state["tema"]]

# Estilização Global Dinâmica (Verifica se está logado para aplicar o fundo da tela de login ou o tema padrão)
estilo_fundo_login = ""
if not st.session_state.get("logado", False):
    estilo_fundo_login = f"""
    <style>
    /* Fundo com a imagem e película suave */
    root, html, body, [data-testid="stAppViewContainer"], .stApp {{
        background: #59452d url('{BG_LOGIN_URL}') !important;
        background-size: cover !important;
        background-position: center center !important;
        background-repeat: no-repeat !important;
        background-attachment: fixed !important;
    }}
    /* Torna os containers internos transparentes */
    .main, [data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"], header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    /* Cartão do formulário de login translúcido */
    div[data-testid="stVerticalBlock"] > div:has(div.login-brand-title) {{
        background: rgba(255, 255, 255, 0.50) !important;
        padding: 40px !important;
        border-radius: 16px !important;
        border: 1.5px solid rgba(197, 160, 89, 0.4) !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.08) !important;
        backdrop-filter: blur(6px) !important;
    }}
    
    /* Força o tamanho do título em qualquer tag interna */
.login-brand-title, .login-brand-title * {{
    font-size: 65px !important;
    font-weight: 1100 !important;
    color: #FFFFFF !important;
    text-transform: uppercase !important;
    letter-spacing: 2px !important;
    text-shadow: 0 2px 6px rgba(0,0,0,0.7) !important;
    line-height: 1.2 !important;
}}

/* Força o tamanho do slogan */
.login-brand-subtitle, .login-brand-subtitle * {{
    font-size: 35px !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
    text-shadow: 0 1px 4px rgba(0,0,0,0.7) !important;
}}
    
    /* Deixa os rótulos (E-mail ou Usuário, Senha) na cor branca */
    .stTextInput label, [data-testid="stWidgetLabel"] p, label {{
        color: #FFFFFF !important;
        font-weight: 600 !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.4) !important;
    }}
    
    /* Deixa os textos do botão de rádio (Acessar / Criar Conta) na cor branca */
    .stRadio label span {{
        color: #FFFFFF !important;
        font-weight: 600 !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.4) !important;
    }}
    </style>
    """
else:
    # Defina a nova URL da imagem para o pós-login aqui:
    BG_LOGADO_URL = "https://i.postimg.cc/2yKkfFVt/Na-Updated-Yesterday-nao-dependemos-da-sorte-O-planejamento-e-que-nos-move-(8).jpg"
    
    estilo_fundo_login = f"""
    <style>
    html, body, [data-testid="stAppViewContainer"], .stApp {{ 
        background: {TK['bg']} !important;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif !important;
    }}

    /* Transição pós-login: enquanto a tela de login antiga ainda está na página,
       mantém o fundo com a imagem da marca e esconde o conteúdo até o painel carregar */
    .stApp:has(.login-brand-title) {{
        background: #59452d url('{BG_LOGIN_URL}') center center / cover no-repeat fixed !important;
    }}
    .stApp:has(.login-brand-title) [data-testid="stAppViewContainer"],
    .stApp:has(.login-brand-title) [data-testid="stMain"],
    .stApp:has(.login-brand-title) .main,
    .stApp:has(.login-brand-title) [data-testid="stMainBlockContainer"],
    .stApp:has(.login-brand-title) header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    .stApp:has(.login-brand-title) [data-testid="stMainBlockContainer"],
    .stApp:has(.login-brand-title) section[data-testid="stSidebar"] {{
        visibility: hidden !important;
    }}
    .stApp:has(.login-brand-title)::after {{
        content: "UPDATED YESTERDAY\\A Carregando seu painel…";
        white-space: pre;
        text-align: center;
        position: fixed;
        left: 50%;
        top: 50%;
        transform: translate(-50%, -50%);
        z-index: 1000000;
        pointer-events: none;
        font-family: 'Cinzel', serif;
        font-weight: 700;
        font-size: 1.5rem;
        letter-spacing: 3px;
        line-height: 1.8;
        color: #E3C684;
        text-shadow: 0 2px 8px rgba(0, 0, 0, 0.8);
        animation: uy-pulso 1.4s ease-in-out infinite;
    }}
    @keyframes uy-pulso {{
        0%, 100% {{ opacity: 0.65; }}
        50% {{ opacity: 1; }}
    }}
    </style>
    """

# Injeta o estilo ativo na página
st.markdown(estilo_fundo_login, unsafe_allow_html=True)

# A sobreposição de login é controlada diretamente pelo navegador (ver bloco de login).
_veu_carregamento = st.empty()

# --- 2. FUNÇÕES DE SUPORTE E BANCO ---
@st.cache_resource
def get_engine():
    db_url = st.secrets.get("database_url") or os.environ.get("database_url")
    if not db_url:
        st.error("Erro crítico: Configuração do banco de dados não encontrada.")
        st.stop()
    return create_engine(db_url.replace("postgres://", "postgresql://", 1), pool_pre_ping=True)

def renderizar_modulo_sincronizacao_offline(emp_id):
    """Injeta o motor de sincronização offline e o receptor Python para gravar no PostgreSQL."""
    
    with st.form("form_global_sync", clear_on_submit=True):
        payload_sync = st.text_input("payload_offline", key="payload_offline", label_visibility="collapsed")
        btn_processar_sync = st.form_submit_button("ProcessarSyncOffline")

        if btn_processar_sync and payload_sync:
            try:
                import json
                dados = json.loads(payload_sync)
                engine = get_engine()
                with engine.connect() as conn:
                    for item in dados:
                        tipo = item.get("tipo")
                        
                        if tipo == "chamado_motorista":
                            conn.execute(text("""
                                INSERT INTO chamados (motorista, prefixo, descricao, data_solicitacao, status, empresa_id) 
                                VALUES (:m, :p, :d, :dt, 'Pendente', :eid)
                            """), {
                                "m": item.get("motorista", "Desconhecido"),
                                "p": item.get("prefixo", "S/P"),
                                "d": item.get("descricao", ""),
                                "dt": str(datetime.now().date()),
                                "eid": str(emp_id)
                            })
                            
                        elif tipo == "agendamento_direto":
                            pref = item.get("prefixo", "S/P")
                            dt_exec = item.get("data", str(datetime.now().date()))
                            
                            h_prox, o_prox = obter_medidor_proximo(engine, emp_id, pref, dt_exec)
                            desc_final = f"{item.get('descricao', '')} | [Leitura Ref (Sync): Horímetro {h_prox}h, Odômetro {o_prox}km]"
                            nova_os = obter_proxima_os(engine, emp_id)
                            
                            conn.execute(text("""
                                INSERT INTO tarefas (data, executor, prefixo, inicio_disp, fim_disp, descricao, area, tipo_os, turno, origem, empresa_id, numero_os) 
                                VALUES (:dt, :ex, :pr, :ti, :tf, :ds, :ar, :tp, :tu, 'Direto Offline', :eid, :nos)
                            """), {
                                "dt": dt_exec, "ex": item.get("executor", ""), "pr": pref, 
                                "ti": item.get("inicio", ""), "tf": item.get("fim", ""), 
                                "ds": desc_final, "ar": item.get("area", "Mecânica"), "tp": item.get("tipo_os", "Corretiva"), 
                                "tu": item.get("turno", "Não definido"), "eid": str(emp_id), "nos": nova_os
                            })
                            
                        elif tipo == "baixa_tecnica":
                            h_b = float(item.get("horimetro") or 0.0)
                            o_b = float(item.get("odometro") or 0.0)
                            resp_extras = ""
                            if item.get("val_medido"): resp_extras += f" | [Valor Medido: {item.get('val_medido')}]"
                            if item.get("status_check"): resp_extras += f" | [Status: {item.get('status_check')}]"
                            
                            relato_final = f"Execução: {item.get('relato_base')}{resp_extras}; Mecânico: {item.get('exec_baixa')}; Horário: {item.get('ini_baixa')}-{item.get('fim_baixa')} | [Baixa - Horímetro: {h_b}h, Odômetro: {o_b}km]"
                            
                            conn.execute(text("""
                                UPDATE tarefas 
                                SET realizado = True, 
                                    data = :dt_baixa,
                                    descricao = 'OS: ' || :os || '; Prefixo: ' || :pref || '; ' || COALESCE(descricao, '') || '; ' || :relato
                                WHERE id = :id_banco AND empresa_id = :eid
                            """), {
                                "dt_baixa": item.get("data_baixa"),
                                "relato": relato_final, "os": str(item.get("numero_os")),
                                "pref": item.get("prefixo"), "id_banco": int(item.get("id_tarefa")),
                                "eid": str(emp_id)
                            })
                            
                    conn.commit()
                st.session_state.pending_toast = "☁️ Dados offline sincronizados com o servidor!"
                st.cache_data.clear()
                st.rerun() 
            except Exception as e:
                print(f"Erro Sync Offline: {e}")

    # Motor JavaScript Atualizado (Acha o botão de forma invisível)
    components.html(f"""
        <div id="sync-status-box" style="position: fixed; bottom: 10px; left: 10px; z-index: 999999; font-family: sans-serif; font-size: 11px; background: #3B2E25; color: #fff; padding: 4px 10px; border-radius: 6px; border: 1px solid #C5A059; display: none;">
            📶 <span id="sync-text">Online - Sincronizado</span>
        </div>
        <script>
            const empresaId = "{emp_id}";
            let db;
            const request = indexedDB.open("Up2Today_OfflineDB", 1);
            
            request.onerror = function(event) {{ console.error("Erro banco offline:", event); }};
            
            request.onupgradeneeded = function(event) {{
                db = event.target.result;
                if (!db.objectStoreNames.contains("fila_offline")) {{
                    db.createObjectStore("fila_offline", {{ keyPath: "id", autoIncrement: true }});
                }}
            }};
            
            request.onsuccess = function(event) {{
                db = event.target.result;
                verificarConexaoEEnviar();
            }};
            
            window.addEventListener('online',  () => {{ atualizarStatusRede(true); verificarConexaoEEnviar(); }});
            window.addEventListener('offline', () => {{ atualizarStatusRede(false); }});
            
            function atualizarStatusRede(isOnline) {{
                const box = document.getElementById('sync-status-box');
                const txt = document.getElementById('sync-text');
                box.style.display = 'block';
                if (isOnline) {{
                    box.style.background = '#2E7D32';
                    txt.innerText = 'Online - Sincronizando...';
                }} else {{
                    box.style.background = '#D32F2F';
                    txt.innerText = 'Modo Offline - Dados salvos localmente';
                }}
            }}
            
            function verificarConexaoEEnviar() {{
                if (navigator.onLine && db) {{
                    const transaction = db.transaction(["fila_offline"], "readwrite");
                    const store = transaction.objectStore("fila_offline");
                    const req = store.getAll();
                    
                    req.onsuccess = function() {{
                        const pendentes = req.result;
                        if (pendentes && pendentes.length > 0) {{
                            const payloadStr = JSON.stringify(pendentes);
                            const doc = window.parent.document;
                            
                            // Busca robusta e imune ao CSS display: none
                            const inputOffline = doc.querySelector('input[aria-label="payload_offline"]');
                            
                            if (inputOffline) {{
                                const btnSubmitSync = inputOffline.closest('div[data-testid="stForm"]').querySelector('button');

                                if (btnSubmitSync) {{
                                    let nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                                    nativeInputValueSetter.call(inputOffline, payloadStr);
                                    inputOffline.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                    
                                    setTimeout(() => {{
                                        btnSubmitSync.click();
                                        const clearTx = db.transaction(["fila_offline"], "readwrite");
                                        clearTx.objectStore("fila_offline").clear();
                                        
                                        document.getElementById('sync-text').innerText = 'Sincronizado com Sucesso!';
                                        setTimeout(() => {{ document.getElementById('sync-status-box').style.display = 'none'; }}, 4000);
                                    }}, 150);
                                }}
                            }}
                        }} else {{
                            setTimeout(() => {{ document.getElementById('sync-status-box').style.display = 'none'; }}, 2000);
                        }}
                    }};
                }}
            }}
        </script>
    """, height=0)

@st.cache_data(ttl=30, show_spinner=False)
def carregar_tarefas_empresa(emp_id):
    engine = get_engine()
    return pd.read_sql(text("SELECT * FROM tarefas WHERE empresa_id = :eid ORDER BY data DESC, id DESC"), engine, params={"eid": str(emp_id)})

@st.cache_data(ttl=30, show_spinner=False)
def carregar_planos_master_empresa(emp_id):
    engine = get_engine()
    return pd.read_sql(text("SELECT id, nome_plano, tipo_os, area, prefixo, tipo_criterio, intervalo_valor FROM planos_master WHERE empresa_id = :eid ORDER BY id DESC"), engine, params={"eid": str(emp_id)})

@st.cache_data(ttl=30, show_spinner=False)
def carregar_medidores_empresa(emp_id):
    engine = get_engine()
    return pd.read_sql(text("SELECT prefixo, data_leitura, horimetro, odometro FROM medidores_frota WHERE empresa_id = :eid ORDER BY data_leitura DESC"), engine, params={"eid": str(emp_id)})

def obter_llm():
    api_key = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY")
    return api_key

def pesquisar_solucao_web(termo_busca: str) -> str:
    try:
        query = f"manutencao automotiva defeito {termo_busca} causa solucao"
        with DDGS() as ddgs:
            resultados = list(ddgs.text(query, max_results=2))
            if resultados:
                trechos = [r.get("body", "") for r in resultados if "body" in r]
                return " ".join(trechos)
        return ""
    except Exception:
        return ""

def chamar_groq_direto(prompt_texto, api_key):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": prompt_texto}], "temperature": 0.0}
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"].strip()
        else:
            return f"Erro da API Groq ({response.status_code}): {response.text}"
    except Exception as e:
        return f"Erro de conexão: {str(e)}"

import unicodedata
def remover_acentos(texto):
    if not texto: return ""
    nfkd = unicodedata.normalize('NFKD', str(texto))
    return "".join([c for c in nfkd if not unicodedata.combining(c)]).lower()

def buscar_historico_relevante(sintoma, emp_id, prefixo=None):
    engine = get_engine()
    query_geral_frota = text("""
        SELECT data, prefixo, descricao, COALESCE(executor, 'Não informado') as executor, numero_os, realizado 
        FROM tarefas WHERE empresa_id = :eid AND realizado = TRUE ORDER BY id DESC
    """)
    try:
        historico_formatado = []
        vistos = set()
        with engine.connect() as conn:
            resultados = conn.execute(query_geral_frota, {"eid": str(emp_id)}).fetchall()
            for r in resultados:
                dt = str(r[0]) if r[0] else "Data S/N"
                pref = str(r[1]) if r[1] else "S/P"
                desc = str(r[2]).strip() if r[2] else ""
                execut = str(r[3]) if r[3] else "Não informado"
                num_os = f"OS {r[4]}" if r[4] else "Sem Nº"
                linha = f"[Veículo {pref}] Data: {dt} | {num_os} | Descrição/Serviço: {desc} | Mecânico: {execut}"
                if linha not in vistos:
                    vistos.add(linha)
                    historico_formatado.append(linha)
        return historico_formatado if historico_formatado else []
    except Exception as e:
        return []

def triagem_mr_halley(sintoma, emp_id, prefixo=None, incluir_saudacao=False):
    try:
        api_key = obter_llm()
        if not api_key: return "Erro: Chave da API Groq não configurada."
        historicos = buscar_historico_relevante(sintoma, emp_id, prefixo=prefixo)
        historico_formatado = "\n".join(historicos) if historicos else "Nenhum registro anterior na frota."

        prompt_inteligente = f"""
Você é o Mr. Halley, assistente técnico de manutenção da plataforma Up 2 Today.
Veículo em análise: {prefixo if prefixo else "Não informado"}
Sintoma Relatado: "{sintoma}"

Histórico de Ordens de Serviço Concluídas na Frota (Banco Inteiro):
{historico_formatado}

INSTRUÇÕES OBRIGATÓRIAS DE ANÁLISE E RESPOSTA:
1. Analise semanticamente a lista de histórico da frota acima. Existe algum registro anterior cujo problema e solução correspondam de forma lógica e verdadeira ao sintoma atual ("{sintoma}")?
2. REGRAS DE OURO PARA A FONTE:
   - SE houver um histórico correspondente e útil na lista: Utilize-o e inicie a resposta obrigatoriamente com a frase exata: "Baseado no histórico local da frota, recomenda-se"
   - SE NÃO houver nenhum histórico compatível na lista (ou se os registros forem de componentes totalmente diferentes): Ignore o histórico e utilize pesquisa/conhecimento técnico externo, iniciando a resposta obrigatoriamente com a frase exata: "Não identificamos registros de falhas semelhantes. Mas com base em pesquisas externas, recomenda‑se"
3. Nunca misture as origens. A resposta deve ser coerente, lógica e concisa (máximo de 30 palavras).
"""
        resposta = chamar_groq_direto(prompt_inteligente, api_key)
        return resposta
    except Exception as e:
        return f"⚠️ Erro interno na IA: {str(e)}"
        
def processar_comando_os(texto_usuario, emp_id):
    if "rascunho_os" not in st.session_state: st.session_state.rascunho_os = None
    if "aguardando_confirmacao_os" not in st.session_state: st.session_state.aguardando_confirmacao_os = False
    hoje_str = str(datetime.now().date())
    rascunho = st.session_state.rascunho_os or {}
    texto_baixo = texto_usuario.lower().strip()

    if texto_baixo in ["cancelar", "cancela", "esquece", "não quero mais", "sair"]:
        st.session_state.rascunho_os = None
        st.session_state.aguardando_confirmacao_os = False
        return "❌ Agendamento de Ordem de Serviço cancelado."

    palavras_confirmacao = ["ok", "sim", "tudo certo", "pode agendar", "confirmo", "confirmar", "fechar", "gerar", "certo", "ok."]
    eh_confirmacao = (st.session_state.aguardando_confirmacao_os and (texto_baixo in palavras_confirmacao or any(texto_baixo.startswith(p) for p in ["ok", "sim", "confirmo"])))

    if eh_confirmacao:
        try:
            engine = get_engine()
            nova_os = obter_proxima_os(engine, emp_id)
            pref_final = rascunho.get("prefixo", "S/P")
            desc_final = rascunho.get("descricao", "Serviço via chat")
            exec_final = rascunho.get("executor", "Não definido")
            data_final = rascunho.get("data", hoje_str)
            area_final = rascunho.get("area", "Mecânica")
            turno_final = rascunho.get("turno", "Não definido")
            inicio_final = rascunho.get("inicio", "00:00")
            fim_final = rascunho.get("fim", "00:00")

            with engine.connect() as conn:
                conn.execute(
                    text("""
                        INSERT INTO tarefas (data, executor, prefixo, inicio_disp, fim_disp, descricao, area, turno, origem, empresa_id, numero_os)
                        VALUES (:dt, :ex, :pr, :ti, :tf, :ds, :ar, :tu, 'Chat Mr. Halley', :eid, :nos)
                    """),
                    {"dt": str(data_final), "ex": str(exec_final), "pr": str(pref_final), "ti": str(inicio_final), "tf": str(fim_final), "ds": str(desc_final), "ar": str(area_final), "tu": str(turno_final), "eid": str(emp_id), "nos": int(nova_os)}
                )
                conn.commit()

            st.session_state.rascunho_os = None
            st.session_state.aguardando_confirmacao_os = False
            return (f"✅ **Ordem de Serviço Nº {nova_os} gerada com sucesso!**\n\n- **Veículo:** {pref_final}\n- **Serviço:** {desc_final}\n- **Área:** {area_final}\n- **Data:** {data_final}\n- **Turno:** {turno_final}\n- **Horário:** {inicio_final} às {fim_final}\n- **Executor:** {exec_final}\n\n*A OS já foi enviada diretamente para a Agenda Principal.*")
        except Exception as e:
            return f"❌ Ocorreu um erro ao salvar a OS no banco: {str(e)}"

    api_key = obter_llm()
    if not api_key: return None

    veiculo_contexto = "Não informado"
    relato_contexto = ""
    if "analises_halley" in st.session_state and st.session_state.analises_halley:
        veiculo_contexto = str(st.session_state.analises_halley[-1].get("veiculo", "Não informado"))
        relato_contexto = str(st.session_state.analises_halley[-1].get("relato", ""))

    ultimas_msgs = ""
    if "mensagens_chat_halley" in st.session_state and st.session_state.mensagens_chat_halley:
        mensagens_recentes = st.session_state.mensagens_chat_halley[-6:]
        ultimas_msgs = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in mensagens_recentes])

    template_fluxo = f"""
Você é o assistente Mr. Halley da plataforma Up 2 Today, especialista em agendamento de OS.
Histórico Recente da Conversa no Chat:
{ultimas_msgs if ultimas_msgs else "Nenhuma mensagem anterior."}
Mensagem Atual do Usuário: "{texto_usuario}"
Rascunho Existente de OS: {json.dumps(rascunho, ensure_ascii=False)}
Em Fluxo de OS Ativo? {bool(rascunho or st.session_state.aguardando_confirmacao_os)}

DIRETRIZ CRÍTICA DE INTERRUPÇÃO:
- Se a mensagem atual do usuário for uma pergunta sobre o sistema, funcionalidades, dúvidas gerais ou qualquer assunto que mude de contexto, você DEVE cancelar o fluxo de OS imediatamente retornando {{"em_fluxo_os": false}}.
- Se o usuário estiver de fato fornecendo dados para continuar o preenchimento da OS, mantenha {{"em_fluxo_os": true}} e preencha os campos.

Responda EXCLUSIVAMENTE em formato JSON puro:
Se for interrupção: {{"em_fluxo_os": false}}
Se for continuação: {{"em_fluxo_os": true, "prefixo": "...", "descricao": "...", "executor": "...", "data": "...", "area": "...", "turno": "...", "inicio": "...", "fim": "..."}}
"""
    try:
        resultado = chamar_groq_direto(template_fluxo, api_key)
        resultado_limpo = resultado.replace("```json", "").replace("```", "").strip()
        dados = json.loads(resultado_limpo)

        if not dados.get("em_fluxo_os"):
            st.session_state.rascunho_os = None
            st.session_state.aguardando_confirmacao_os = False
            return None

        novo_rascunho = rascunho.copy()
        for k in ["prefixo", "descricao", "executor", "data", "area", "turno", "inicio", "fim"]:
            v = dados.get(k)
            if v and v not in ["...", "None", "null", "Não informado"]: novo_rascunho[k] = v

        texto_usuario_lower = texto_usuario.lower()
        pede_mesmo_veiculo = any(termo in texto_usuario_lower for termo in ["mesmo veículo", "mesmo carro", "desse veículo", "desse carro", "dele", "mesmo", "este mesmo veículo"])
        if not novo_rascunho.get("prefixo") or str(novo_rascunho.get("prefixo")).lower() in ["desse", "desse veículo", "último"]:
            if pede_mesmo_veiculo and veiculo_contexto != "Não informado": novo_rascunho["prefixo"] = veiculo_contexto
            else: novo_rascunho["prefixo"] = None
                
        pede_mesmo_problema = any(termo in texto_usuario_lower for termo in ["mesmo problema", "mesmo defeito", "igual", "mesma falha"])
        if not novo_rascunho.get("descricao") or str(novo_rascunho.get("descricao")).lower() in ["mesmo problema", "problema"]:
            if pede_mesmo_problema and relato_contexto: novo_rascunho["descricao"] = relato_contexto
            else: novo_rascunho["descricao"] = None

        if not novo_rascunho.get("turno"): novo_rascunho["turno"] = "Não definido"
        if not novo_rascunho.get("inicio"): novo_rascunho["inicio"] = "00:00"
        if not novo_rascunho.get("fim"): novo_rascunho["fim"] = "00:00"

        st.session_state.rascunho_os = novo_rascunho

        campos_faltantes = []
        if not novo_rascunho.get("prefixo"): campos_faltantes.append("Prefixo do Veículo")
        if not novo_rascunho.get("descricao"): campos_faltantes.append("Descrição do Serviço")
        if not novo_rascunho.get("executor"): campos_faltantes.append("Mecânico Responsável")
        if not novo_rascunho.get("data"): campos_faltantes.append("Data de Agendamento")
        if not novo_rascunho.get("area"): campos_faltantes.append("Área (Mecânica, Elétrica, Borracharia, Chapeamento ou Limpeza)")

        if campos_faltantes:
            st.session_state.aguardando_confirmacao_os = False
            return f"Para prosseguir com a abertura da OS, por favor informe:\n\n- **{', '.join(campos_faltantes)}**\n\n*(Horários e Turno são opcionais)*"

        st.session_state.aguardando_confirmacao_os = True
        return f"📋 **Resumo da Ordem de Serviço:**\n\n- **Veículo:** {novo_rascunho.get('prefixo')}\n- **Serviço:** {novo_rascunho.get('descricao')}\n- **Área:** {novo_rascunho.get('area')}\n- **Data:** {novo_rascunho.get('data')}\n- **Turno:** {novo_rascunho.get('turno')}\n- **Horário:** {novo_rascunho.get('inicio')} às {novo_rascunho.get('fim')}\n- **Executor:** {novo_rascunho.get('executor')}\n\n👉 Digite **Ok** para confirmar ou informe ajustes."
    except Exception:
        return None
        
def responder_chat_mr_halley(mensagem_usuario, emp_id):
    texto_baixo = mensagem_usuario.lower().strip()
    agradecimentos = ["obrigado", "muito obrigado", "valeu", "show", "perfeito", "agradeço", "obrigada", "tmj", "grato"]
    if any(texto_baixo.startswith(term) or texto_baixo == term for term in agradecimentos):
        return "Por nada! Qualquer dúvida técnica ou se precisar agendar uma nova OS, estou à disposição. 🛠️"

    saudacoes = ["olá", "ola", "bom dia", "boa tarde", "boa noite", "fala halley", "oi"]
    if texto_baixo in saudacoes:
        return "Olá! Como posso ajudar com as manutenções da frota hoje?"

    resposta_os = processar_comando_os(mensagem_usuario, emp_id)
    if resposta_os: return resposta_os

    api_key = obter_llm()
    if not api_key: return "Desculpe, a conexão com a IA (GROQ_API_KEY) não está configurada nos Secrets do Streamlit."

    contexto_foco_atual = "Nenhum chamado foi analisado recentemente nesta tela."
    prefixo_foco = None
    if "analises_halley" in st.session_state and st.session_state.analises_halley:
        ultima = st.session_state.analises_halley[-1]
        prefixo_foco = ultima.get("veiculo")
        contexto_foco_atual = f"ÚLTIMA ANÁLISE REALIZADA (FOCO ATUAL):\n- Veículo em análise: {ultima['veiculo']}\n- Falha/Sintoma relatado: '{ultima['relato']}'\n- Diagnóstico emitido: {ultima['parecer']}"

    historicos_banco = buscar_historico_relevante(mensagem_usuario, emp_id, prefixo=prefixo_foco)
    contexto_banco = "REGISTROS E HISTÓRICOS DE MANUTENÇÃO NO BANCO:\n" + ("\n".join(historicos_banco) if historicos_banco else "Nenhum registro anterior no banco.")

    manual_plataforma = """
FUNCIONALIDADES E PASSO A PASSO DA PLATAFORMA UP 2 TODAY:
1. Dashboard: Visão geral da operação e métricas principais.
2. Agenda Principal: Centro operacional para controle de janelas de box e manutenções.
3. Cadastro Direto: Aba onde o gestor pode cadastrar e abrir Ordens de Serviço (OS) diretamente, além de gerenciar preventivas e revisões periódicas.
4. Chamados Oficina: Espaço do administrador para visualizar, avaliar, aprovar e processar os chamados enviados pela ponta.
5. OSs Pendentes (Baixa Técnica): Aba onde o gestor clica na linha da OS para preencher a execução e dar a baixa técnica.
6. OSs Concluídas: Histórico e relatórios exportáveis de serviços finalizados.
7. Perfil Motorista / Abrir Solicitação: Aba onde o motorista preenche o prefixo e a descrição para abrir novos chamados de forma remota.
8. Chat Mr. Halley: Assistente virtual integrado para triagem de falhas, consulta de histórico e abertura conversacional de Ordens de Serviço (OS).
"""

    template_geral = f"""
Você é o Mr. Halley, assistente técnico de manutenção, telemetria e suporte da plataforma Up 2 Today.
{contexto_foco_atual}
{contexto_banco}
{manual_plataforma}
Pergunta do Usuário: "{mensagem_usuario}"
DIRETRIZES DE RESPOSTA:
1. Responda de forma direta, clara e baseada estritamente no manual da plataforma acima.
2. Se o usuário perguntar onde abrir chamados, explique que os motoristas abrem na aba **Abrir Solicitação** (no perfil de motorista), o gestor aprova em **Chamados Oficina**, ou pode abrir OS diretamente na aba **Cadastro Direto**.
3. Se o usuário perguntar sobre baixa de OS, indique a aba **OSs Pendentes**.
4. Mantenha um tom profissional e técnico (máximo de 4 frases).
"""
    try:
        return chamar_groq_direto(template_geral, api_key)
    except Exception as e:
        return f"Erro ao processar consulta: {str(e)}"
        
def renderizar_chat_flutuante(emp_id):
    URL_AVATAR_HALLEY = _avatar_halley()
    if "chat_aberto_usuario" not in st.session_state: st.session_state.chat_aberto_usuario = False
    if "mensagens_chat_halley" not in st.session_state: st.session_state.mensagens_chat_halley = [{"role": "assistant", "content": "Olá! Sou o Mr. Halley. Como posso te ajudar com a frota?"}]
    qtd_analises = len(st.session_state.get("analises_halley", []))
    label_status = f"💬 Mr. Halley ({qtd_analises})" if qtd_analises > 0 else "💬 Mr. Halley (IA)"

    st.markdown("""
        <style>
        div.st-key-chat_flutuante_expander div[data-testid="stExpander"] { position: fixed !important; bottom: 20px !important; right: 20px !important; width: 410px !important; z-index: 999999 !important; background-color: #ffffff !important; border: 2px solid #C5A059 !important; border-radius: 12px !important; box-shadow: 0px 6px 20px rgba(0, 0, 0, 0.25) !important; }
        div.st-key-chat_flutuante_expander details[data-testid="stExpander"][open] { max-height: 80vh !important; }
        div.st-key-chat_flutuante_expander div[data-testid="stExpander"] div[data-testid="stChatMessage"] p { font-size: 0.95rem !important; line-height: 1.45 !important; }
        div.st-key-chat_flutuante_expander div[data-testid="stExpander"] div[data-testid="stChatMessage"] img, div.st-key-chat_flutuante_expander div[data-testid="stExpander"] div[data-testid="stChatMessageAvatarCustom"] { width: 44px !important; height: 44px !important; min-width: 44px !important; min-height: 44px !important; border-radius: 50% !important; }
        </style>
    """, unsafe_allow_html=True)

    with st.container(key="chat_flutuante_expander"):
        with st.expander(label_status, expanded=st.session_state.chat_aberto_usuario):
            chat_box = st.container(height=390)
            with chat_box:
                for msg in st.session_state.mensagens_chat_halley:
                    avatar = URL_AVATAR_HALLEY if msg["role"] == "assistant" else "👤"
                    with st.chat_message(msg["role"], avatar=avatar): st.markdown(msg["content"])
            if prompt := st.chat_input("Dúvida técnica ou agendar OS...", key="chat_flutuante_input"):
                st.session_state.chat_aberto_usuario = True
                st.session_state.mensagens_chat_halley.append({"role": "user", "content": prompt})
                with chat_box:
                    with st.chat_message("user", avatar="👤"): st.markdown(prompt)
                    with st.chat_message("assistant", avatar=URL_AVATAR_HALLEY):
                        with st.spinner("Processando..."):
                            resp = responder_chat_mr_halley(prompt, emp_id)
                            st.markdown(resp)
                st.session_state.mensagens_chat_halley.append({"role": "assistant", "content": resp})
                components.html("""<script>const chatContainers = window.parent.document.querySelectorAll('div[data-testid="stVerticalBlock"]'); chatContainers.forEach(c => { if (c.scrollTop !== undefined) c.scrollTop = c.scrollHeight; });</script>""", height=0)
                st.rerun()
            
def gerar_pdf_manual_oficial_pro():
    class PDF(FPDF):
        def header(self):
            self.set_font("Arial", "B", 25)
            self.set_text_color(27, 34, 76) 
            self.cell(10, 10, "U", 0, 0)
            self.set_text_color(49, 173, 100)
            self.cell(20, 10, "2T", 0, 1)
            self.ln(5)
        def footer(self):
            self.set_y(-15)
            self.set_font("Arial", "I", 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, f"Pagina {self.page_no()}", 0, 0, 'C')

    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font("Arial", "B", 35)
    pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 20, "MANUAL MASTER", ln=True, align='C')
    pdf.set_font("Arial", "B", 28)
    pdf.set_text_color(49, 173, 100)
    pdf.cell(190, 15, "UP 2 TODAY", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("Arial", "I", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.set_font("Arial", "", 10)  # Garanta que a fonte está definida
    pdf.cell(190, 6, "Nós não dependemos de sorte.", ln=True, align='c')
    pdf.cell(190, 6, "Planejamento é o que nos move.", ln=True, align='c')
    pdf.add_page()
    pdf.set_font("Arial", "B", 18); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 15, "SUMARIO", ln=True); pdf.ln(10)
    
    itens_sumario = [
        ("1. Introducao e Ganhos Estrategicos", "3"),
        ("2. Fluxo de Trabalho (Workflow)", "4"),
        ("3. Operacao da Logistica (Janelas)", "5"),
        ("4. Perfis de Acesso (Admin vs Motorista)", "6"),
        ("5. Guia: Chamados Oficina", "7"),
        ("6. Guia: Agenda Principal", "8"),
        ("7. Guia: Cadastro Direto", "9"),
        ("8. Assistente Virtual e Pendencias", "10")
    ]
    for titulo, pagina in itens_sumario:
        pdf.set_font("Arial", "B", 12); pdf.set_text_color(0)
        largura_titulo = pdf.get_string_width(titulo)
        pdf.cell(largura_titulo + 2, 10, titulo, 0, 0)
        espaco_pontos = 175 - largura_titulo
        pdf.set_font("Arial", "", 12)
        pdf.cell(espaco_pontos, 10, "." * int(espaco_pontos/1.5), 0, 0)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(10, 10, pagina, 0, 1, 'R')

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "1. INTRODUCAO E GANHOS ESTRATEGICOS", ln=True)
    pdf.set_font("Arial", "", 11); pdf.set_text_color(0)
    pdf.multi_cell(190, 7, "O Up 2 Today e uma plataforma de gestao integrada que une a operacao de pista (Motoristas), o planejamento (Logistica) e a execucao (Oficina). O objetivo central e garantir que nenhum veiculo fique parado alem do tempo estritamente necessario.\n\nGANHOS PARA A EMPRESA:\n- Reducao de ate 30% no Lead Time de manutencao.\n- Eliminacao total de papeis e planilhas paralelas.\n- Historico digital real por prefixo e placa.\n- Comunicacao instantanea entre motorista e oficina.")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "2. FLUXO DE TRABALHO (WORKFLOW)", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "O ciclo de vida de uma manutencao no Up 2 Today segue tres etapas fundamentais:\n\n1. Solicitacao: O motorista aponta a falha de forma remota via portal.\n2. Aprovacao: O gestor avalia a gravidade, define o executor e a area responsavel.\n3. Execucao: A oficina realiza o servico dentro da janela programada, garantindo a eficiencia.")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "3. OPERACAO DA LOGISTICA (JANELAS)", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "A logistica e a peca-chave para o preenchimento da disponibilidade na Agenda Principal.\nOs campos 'Inicio Disp.' e 'Fim Disp.' permitem que a oficina organize o patio, sabendo exatamente quando o veiculo estara livre para o box, evitando ociosidade da equipe.")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "4. PERFIS DE ACESSO (ADMIN VS MOTORISTA)", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "PERFIL ADMINISTRADOR: Possui visao sistemica. Responsavel por triar chamados, gerenciar a agenda, cadastrar novos usuarios e analisar metricas de performance.\n\nPERFIL MOTORISTA: Interface otimizada para dispositivos moveis. O motorista foca em abrir chamados e acompanhar se o seu veiculo ja foi liberado, sem acesso a dados sensiveis.")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "5. GUIA: CHAMADOS OFICINA", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "1. Analise a descricao tecnica enviada pela ponta.\n2. Preencha o Executor, a Data Programada e a Area de destino.\n3. Marque a caixa 'Aprovar?' e confirme o processamento.\n*Importante: Apos aprovado, o servico e migrado instantaneamente para a Agenda Principal.*")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "6. GUIA: AGENDA PRINCIPAL", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "A Agenda e o centro operacional do dia a dia.\n- Filtros: Navegue por data, turno e area de atuacao.\n- Edicao Dinamica: Altere dados diretamente na grade de visualizacao.\n- Conclusao: O check no campo 'OK' e obrigatorio para encerrar o ciclo e gerar o historico.")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "7. GUIA: CADASTRO DIRETO", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "Utilize esta aba para manutencoes programadas (revisoes e trocas de oleo).\nDiferente dos chamados, o cadastro aqui gera um servico direto na agenda. A lista inferior serve para auditoria e exclusao de registros indevidos.")

    pdf.add_page()
    pdf.set_font("Arial", "B", 16); pdf.set_text_color(27, 34, 76)
    pdf.cell(190, 10, "8. ASSISTENTE VIRTUAL E PENDENCIAS", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(190, 7, "O Assistente monitora a integridade dos prazos. O alarme visual no topo indica que ha pendencias de datas passadas. O botao 'Resolver' permite ao gestor dar baixa imediata ou reagendar tarefas para o presente com um unico clique.")

    # Tratamento seguro de bytes compatível com qualquer versão do FPDF
    res = pdf.output(dest='S')
    if isinstance(res, str):
        return res.encode('latin-1', 'replace')
    elif isinstance(res, bytearray):
        return bytes(res)
    return res

def obter_proxima_os(engine, emp_id):
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT MAX(numero_os) FROM tarefas WHERE empresa_id = :eid"), {"eid": str(emp_id)}).fetchone()
            maior_os = result[0]
            if maior_os is None: return 1001 
            return int(maior_os) + 1
    except Exception:
        return 1001

COR_BRONZE = "#4A3C31"  
COR_OURO = "#C5A059"    
COR_CHAPA = "#F7F5F0"   
COR_TEXTO = "#231F20"   

st.set_page_config(page_title=f"{NOME_SISTEMA} - Painel de Controle", layout="wide", page_icon="⚙️")
puxar_topo_para_cima()

css_global_sistema = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&display=swap');

html, body, [data-testid="stAppViewContainer"], .stApp {{ 
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif !important;
}}

/* =========================================================
   1. OCULTAÇÃO DEFINITIVA DOS FORMULÁRIOS PONTE
   ========================================================= */
div[data-testid="stForm"]:has(input[aria-label="payload_offline"]),
div[data-testid="stForm"]:has(input[aria-label="payload_cadastro"]),
div[data-testid="stForm"]:has(input[aria-label="p_sync"]),
div[data-testid="stForm"]:has(input[aria-label="payload_baixa"]) {{
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
}}

/* =========================================================
   2. ESTILIZAÇÃO GLOBAL NATIVA STREAMLIT (Campos, Labels e Inputs)
   ========================================================= */
.main div[data-testid="stTextInput"] label p,
.main div[data-testid="stSelectbox"] label p,
.main div[data-testid="stNumberInput"] label p,
.main div[data-testid="stDateInput"] label p,
.main div[data-testid="stTimeInput"] label p,
.main div[data-testid="stTextArea"] label p,
.main div[data-testid="stMultiSelect"] label p {{
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #231F20 !important;
    margin-bottom: 2px !important;
}}

.main div[data-testid="stTextInput"] input,
.main div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
.main div[data-testid="stNumberInput"] input,
.main div[data-testid="stDateInput"] input,
.main div[data-testid="stTimeInput"] input,
.main div[data-testid="stTextArea"] textarea,
.main div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
    border: 1px solid #C5A059 !important;
    border-radius: 6px !important;
    background-color: #FFFFFF !important;
    color: #231F20 !important;
    font-size: 14px !important;
    padding: 6px 10px !important;
    min-height: 38px !important;
    box-shadow: none !important;
}}

.main div[data-testid="stTextInput"] input:focus,
.main div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within,
.main div[data-testid="stTextArea"] textarea:focus {{
    border-color: #9B783E !important;
    box-shadow: 0 0 0 1px #9B783E !important;
}}

/* Botões Primários Globais Estilo Premium (Amarelo Pastel) */
.main button[kind="primary"], .main button[data-testid="stBaseButton-primary"],
section[data-testid="stSidebar"] button[kind="primary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {{
    background-color: #e3c684 !important;
    color: #231F20 !important;
    font-weight: bold !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 8px 16px !important;
    transition: 0.2s !important;
    font-size: 14px !important;
    min-height: 40px !important;
    height: auto !important;
}}

.main button[kind="primary"]:hover, .main button[data-testid="stBaseButton-primary"]:hover,
section[data-testid="stSidebar"] button[kind="primary"]:hover,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover {{
    background-color: #d1b473 !important;
    color: #231F20 !important;
}}

.main button[kind="primary"] p, .main button[kind="primary"] span,
.main button[data-testid="stBaseButton-primary"] p, .main button[data-testid="stBaseButton-primary"] span,
section[data-testid="stSidebar"] button[kind="primary"] p, section[data-testid="stSidebar"] button[kind="primary"] span {{
    color: #231F20 !important;
    -webkit-text-fill-color: #231F20 !important;
    font-weight: 700 !important;
}}

/* =========================================================
   3. CABEÇALHO, TOPO FIXO E SIDEBAR
   ========================================================= */
header[data-testid="stHeader"] {{
    background: transparent !important;
    visibility: visible !important;
    display: block !important;
    estilo = "height: 3rem !important;"
}}

.main, .main .block-container, div[data-testid="stMainBlockContainer"], div[data-testid="stAppViewBlockContainer"] {{
    padding_estilo = "padding-top: 0rem !important;"
    margin_estilo = "margin-top: 0rem !important;" 
}}

section[data-testid="stSidebar"] {{ 
    background: linear-gradient(180deg, #2A211B 0%, #1D1612 100%) !important; 
    border-right: 1px solid #3D3128 !important;
    overflow: hidden !important;
}}
section[data-testid="stSidebar"] > div:first-child {{
    overflow: hidden !important;
    padding-top: 0rem !important;
    padding-bottom: 0.4rem !important;
    padding-left: 0.6rem !important;
    padding-right: 0.6rem !important;
    display: flex !important;
    flex-direction: column !important;
    height: 100vh !important;
}}
section[data-testid="stSidebar"] * {{
    color: #F0EDE6 !important;
}}

section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{
    gap: 0 !important;
}}
section[data-testid="stSidebar"] hr {{
    margin: 2px 0 20px 0 !important;
    border-color: rgba(197, 160, 89, 0.25) !important;
}}

.logo-container-circular {{
    margin: 0 auto !important;
    border-radius: 50%;
    overflow: hidden;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}}
.logo-img-crop {{
    width: 100%;
    height: 100%;
    object-fit: cover !important;
    display: block;
    margin: 0 auto;
    border-radius: 50%;
}}

.brand-title-gold, .login-brand-title {{
    font-family: 'Cinzel', serif !important;
    font-weight: 800 !important;
    font-size: 0.92rem !important;
    letter-spacing: 1.2px !important;
    background: linear-gradient(135deg, #E6C875 0%, #C5A059 50%, #9B783E 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    margin: 3px auto 0 auto !important;
    text-align: center !important;
    text-transform: uppercase !important;
    white-space: nowrap !important;
    display: block !important;
    width: 100% !important;
}}

.sidebar-nav-title {{
    margin: 10px 0 20px 0 !important;
    padding: 0 !important;
    font-size: 0.82rem !important;
    line-height: 1.15 !important;
    color: #F0EDE6 !important;
}}

section[data-testid="stSidebar"] button[kind="secondary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
section[data-testid="stSidebar"] div[data-testid="stButton"] button[kind="secondary"] {{
    width: 100% !important;
    min-height: 30px !important;
    height: 30px !important;
    margin: 0 !important;
    padding: 2px 8px !important;
    border-radius: 8px !important;
    font-size: 0.90rem !important;
    line-height: 1 !important;
    justify-content: flex-start !important;
    text-align: left !important;
    box-sizing: border-box !important;
    background: transparent !important;
    border-color: transparent !important;
}}

section[data-testid="stSidebar"] button[kind="secondary"] p,
section[data-testid="stSidebar"] button[kind="secondary"] span,
section[data-testid="stSidebar"] button[kind="secondary"] div,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] p,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] span,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] div {{
    font-size: 0.90rem !important;
    line-height: 1 !important;
    margin: 0 !important;
    padding: 0 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    text-align: left !important;
    justify-content: flex-start !important;
}}

section[data-testid="stSidebar"] button[kind="secondary"]:hover,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
section[data-testid="stSidebar"] button[kind="primary"]:hover,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover {{
    background: rgba(0, 0, 0, 0.38) !important;
    border-color: rgba(197, 160, 89, 0.55) !important;
    box-shadow: inset 0 0 0 1px rgba(197, 160, 89, 0.18), 0 2px 8px rgba(0, 0, 0, 0.22) !important;
}}

section[data-testid="stSidebar"] button[kind="primary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"],
section[data-testid="stSidebar"] div[data-testid="stButton"] button[kind="primary"] {{
    width: 100% !important;
    min-height: 30px !important;
    height: 30px !important;
    margin: 0 !important;
    padding: 2px 8px !important;
    border-radius: 8px !important;
    font-size: 0.90rem !important;
    line-height: 1 !important;
    justify-content: flex-start !important;
    text-align: left !important;
    box-sizing: border-box !important;
    background: rgba(197, 160, 89, 0.32) !important;
    border-color: rgba(197, 160, 89, 0.6) !important;
    font-weight: 700 !important;
}}

section[data-testid="stSidebar"] button[kind="primary"] p,
section[data-testid="stSidebar"] button[kind="primary"] span,
section[data-testid="stSidebar"] button[kind="primary"] div,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] p,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] span,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] div {{
    font-size: 0.90rem !important;
    line-height: 1 !important;
    margin: 0 !important;
    padding: 0 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    text-align: left !important;
    justify-content: flex-start !important;
}}

section[data-testid="stSidebar"] button:not([key^="nav_btn_"]) {{
    padding: 0.30rem 0.6rem !important;
    min-height: 30px !important;
    font-size: 0.84rem !important;
    text-align: left !important;
    justify-content: flex-start !important;
}}

button:not(.arrow-btn), 
button[kind="primary"]:not(.arrow-btn), 
button[kind="secondary"]:not(.arrow-btn), 
[data-testid="stBaseButton-primary"]:not(.arrow-btn), 
[data-testid="stBaseButton-secondary"]:not(.arrow-btn) {{
    border-radius: 6px !important;
}}

div.stHorizontalBlock button[kind="primary"] {{
    background-color: {COR_OURO} !important;
    border: 2px solid {COR_BRONZE} !important;
}}

div.stHorizontalBlock button[kind="primary"] p, 
div.stHorizontalBlock button[kind="primary"] span, 
div.stHorizontalBlock button[kind="primary"] div {{
    color: {COR_TEXTO} !important;
    -webkit-text-fill-color: {COR_TEXTO} !important;
}}

.top-fixed-section {{
    position: -webkit-sticky !important;
    position: sticky !important;
    top: 0px !important;
    z-index: 99999 !important;
    background-color: #F7F5F0 !important;
    padding-top: 0px !important; 
    padding-bottom: 2px !important;
    border-bottom: 1.5px solid #E2D9CB !important;
    box-shadow: 0 4px 16px rgba(35, 31, 32, 0.06) !important;
    margin-left: -1.5rem !important;
    margin-right: -1.5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    margin-bottom: 10px !important;
    transform: translateY(-115px) !important; 
}}

.top-fixed-section div[data-testid="stTextInput"] {{
    margin-top: -2px !important;
}}
.top-fixed-section div[data-testid="stPopover"] button {{
    padding: 4px 10px !important;
    min-height: 38px !important;
    font-size: 0.85rem !important;
}}

.metric-card {{
    background: #FFFFFF;
    border-radius: 18px;
    padding: 22px;
    border: 1px solid #EFEAE1;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.03);
    display: flex;
    align-items: center;
    justify-content: space-between;
}}
.metric-icon-box {{
    width: 58px;
    height: 58px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.9rem;
}}
.metric-value {{
    font-size: 2.2rem;
    font-weight: 800;
    color: #1F1915;
    line-height: 1;
    margin-top: 4px;
}}
.metric-label {{
    font-size: 0.9rem;
    color: #8F847B;
    font-weight: 600;
}}

/* Fundo amarelo pastel para os cards/caixas de métricas */
.metric-card {{
    background-color: #e3c684 !important;
    border-color: #c9ab68 !important;
}}

.metric-card *, .metric-value, .metric-label {{
    color: #231F20 !important;
    -webkit-text-fill-color: #231F20 !important;
}}
</style>
"""
st.markdown(css_global_sistema, unsafe_allow_html=True)

# Barra superior na tela de login (fundo é imagem): ícones brancos
if not st.session_state.get("logado", False):
    st.markdown("""
<style>
header[data-testid="stHeader"], header[data-testid="stHeader"] *,
[data-testid="stToolbar"], [data-testid="stToolbar"] *,
[data-testid="stMainMenu"] button, [data-testid="stMainMenu"] span { color: #FFFFFF !important; }
</style>
""", unsafe_allow_html=True)

# Tema dinâmico (somente logado): todas as cores vêm dos tokens de TEMAS
_M = ':is([data-testid="stMain"], .main, [data-testid="stAppViewContainer"] > :not([data-testid="stSidebar"]))'
css_tema = f"""
<style>
:root {{ color-scheme: {TK['scheme']}; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main,
[data-testid="stMainBlockContainer"], [data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {{ background: {TK['bg']} !important; }}
.stApp {{ color: {TK['text']}; }}

/* Barra superior */
header[data-testid="stHeader"] {{ background: transparent !important; }}
header[data-testid="stHeader"] *, [data-testid="stToolbar"] *,
[data-testid="stMainMenu"] button, [data-testid="stMainMenu"] span {{ color: {TK['text']} !important; }}
{_M} .top-fixed-section {{ background-color: {TK['surface']} !important; border-bottom: 1.5px solid {TK['line']} !important; }}

/* Textos */
{_M} h1, {_M} h2, {_M} h3, {_M} h4, {_M} h5, {_M} h6,
{_M} [data-testid="stHeading"] *,
{_M} [data-testid="stMarkdownContainer"] > p,
{_M} [data-testid="stMarkdownContainer"] > ul li,
{_M} [data-testid="stMarkdownContainer"] > ol li,
{_M} [data-testid="stWidgetLabel"] p, {_M} label p, {_M} label span,
{_M} [data-testid="stExpander"] summary, {_M} [data-testid="stExpander"] summary * {{
    color: {TK['text']} !important;
    -webkit-text-fill-color: {TK['text']} !important;
    text-shadow: none !important;
}}
{_M} [data-testid="stCaptionContainer"], {_M} [data-testid="stCaptionContainer"] * {{
    color: {TK['muted']} !important;
    -webkit-text-fill-color: {TK['muted']} !important;
}}
{_M} [data-testid="stMarkdownContainer"] a {{ color: {TK['link']} !important; }}
{_M} [data-testid="stMarkdownContainer"] code {{ background: {TK['surface2']} !important; color: {TK['text']} !important; }}
{_M} hr, {_M} [data-testid="stDivider"] hr {{ border-color: {TK['line']} !important; background-color: {TK['line']} !important; }}

/* Caixas, formulários, expanders e chat */
{_M} div[data-testid="stVerticalBlockBorderWrapper"],
{_M} div[data-testid="stForm"],
{_M} div[data-testid="stExpander"],
{_M} div[data-testid="stChatMessage"] {{
    background-color: {TK['surface']} !important;
    border: 1px solid {TK['line']} !important;
    border-radius: 12px !important;
}}
{_M} div[data-testid="stMetric"] {{
    background-color: {TK['btn_bg']} !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
}}
{_M} div[data-testid="stMetric"] * {{ color: {TK['btn_text']} !important; -webkit-text-fill-color: {TK['btn_text']} !important; }}
.metric-card {{ background-color: {TK['btn_bg']} !important; border-color: {TK['btn_hover']} !important; }}
.metric-card *, .metric-value, .metric-label {{ color: {TK['btn_text']} !important; -webkit-text-fill-color: {TK['btn_text']} !important; }}

/* Campos */
{_M} div[data-testid="stTextInput"] input, {_M} div[data-testid="stNumberInput"] input,
{_M} div[data-testid="stDateInput"] input, {_M} div[data-testid="stTimeInput"] input,
{_M} div[data-testid="stTextArea"] textarea, {_M} div[data-testid="stChatInput"] textarea,
{_M} div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
{_M} div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div,
{_M} div[data-baseweb="input"], {_M} div[data-baseweb="base-input"], {_M} div[data-baseweb="textarea"] {{
    background-color: {TK['input_bg']} !important;
    color: {TK['input_text']} !important;
    -webkit-text-fill-color: {TK['input_text']} !important;
    border-color: {TK['border']} !important;
}}
{_M} div[data-baseweb="select"] *, {_M} div[data-testid="stChatInput"] * {{ color: {TK['input_text']} !important; -webkit-text-fill-color: {TK['input_text']} !important; }}
{_M} div[data-baseweb="select"] svg, {_M} div[data-baseweb="input"] svg {{ fill: {TK['input_text']} !important; }}
{_M} input::placeholder, {_M} textarea::placeholder {{ color: {TK['placeholder']} !important; -webkit-text-fill-color: {TK['placeholder']} !important; opacity: 1 !important; }}
{_M} div[data-testid="stNumberInput"] button {{ background: {TK['surface2']} !important; color: {TK['text']} !important; }}

/* Menus suspensos e popovers (renderizados fora do .main) */
ul[role="listbox"], div[data-baseweb="menu"], [data-testid="stPopoverBody"] {{
    background-color: {TK['surface']} !important;
    border: 1px solid {TK['border']} !important;
}}
ul[role="listbox"] li, ul[role="listbox"] li *, [role="option"], [role="option"] * {{ color: {TK['text']} !important; -webkit-text-fill-color: {TK['text']} !important; }}
[role="option"]:hover, li[aria-selected="true"] {{ background-color: {TK['surface2']} !important; }}
[data-testid="stPopoverBody"] [data-testid="stMarkdownContainer"] p, [data-testid="stPopoverBody"] label p {{ color: {TK['text']} !important; }}

/* Botões */
{_M} button[kind="secondary"], {_M} button[data-testid="stBaseButton-secondary"],
{_M} button[kind="secondaryFormSubmit"], {_M} button[data-testid="stBaseButton-secondaryFormSubmit"],
{_M} button[data-testid="stPopoverButton"] {{
    background-color: {TK['sec_bg']} !important;
    border: 1px solid {TK['border']} !important;
    color: {TK['sec_text']} !important;
}}
{_M} button[kind="secondary"] *, {_M} button[data-testid="stBaseButton-secondary"] *,
{_M} button[kind="secondaryFormSubmit"] *, {_M} button[data-testid="stBaseButton-secondaryFormSubmit"] *,
{_M} button[data-testid="stPopoverButton"] * {{ color: {TK['sec_text']} !important; -webkit-text-fill-color: {TK['sec_text']} !important; }}
{_M} button[kind="secondary"]:hover, {_M} button[data-testid="stBaseButton-secondary"]:hover {{ border-color: {TK['accent']} !important; background-color: {TK['surface2']} !important; }}
{_M} button[kind="primary"], {_M} button[data-testid="stBaseButton-primary"],
{_M} button[kind="primaryFormSubmit"], {_M} button[data-testid="stBaseButton-primaryFormSubmit"] {{ background-color: {TK['btn_bg']} !important; border: 1px solid {TK['border']} !important; }}
{_M} button[kind="primary"]:hover, {_M} button[data-testid="stBaseButton-primary"]:hover,
{_M} button[kind="primaryFormSubmit"]:hover, {_M} button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{ background-color: {TK['btn_hover']} !important; }}
{_M} button[kind="primary"] *, {_M} button[data-testid="stBaseButton-primary"] *,
{_M} button[kind="primaryFormSubmit"] *, {_M} button[data-testid="stBaseButton-primaryFormSubmit"] * {{ color: {TK['btn_text']} !important; -webkit-text-fill-color: {TK['btn_text']} !important; }}

/* Avisos */
div[data-testid="stAlert"] {{ background-color: {TK['info_bg']} !important; border: 1px solid {TK['info_bd']} !important; border-left: 6px solid {TK['info_bd']} !important; border-radius: 10px !important; }}
div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {{ background-color: {TK['ok_bg']} !important; border-color: {TK['ok_bd']} !important; }}
div[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {{ background-color: {TK['warn_bg']} !important; border-color: {TK['warn_bd']} !important; }}
div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {{ background-color: {TK['err_bg']} !important; border-color: {TK['err_bd']} !important; }}
div[data-testid="stAlert"] * {{ color: {TK['info_text']} !important; -webkit-text-fill-color: {TK['info_text']} !important; text-shadow: none !important; }}
div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) * {{ color: {TK['ok_text']} !important; -webkit-text-fill-color: {TK['ok_text']} !important; }}
div[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) * {{ color: {TK['warn_text']} !important; -webkit-text-fill-color: {TK['warn_text']} !important; }}
div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) * {{ color: {TK['err_text']} !important; -webkit-text-fill-color: {TK['err_text']} !important; }}
/* Avisos: o fundo do contêiner interno do Streamlit fica transparente (a cor vem do alerta externo) */
div[data-testid="stAlert"] > div, div[data-testid="stAlert"] [data-testid="stAlertContainer"] {{ background-color: transparent !important; }}

/* Barra fixa de busca */
html body .top-fixed-section {{ background-color: {TK['surface']} !important; border-bottom: 1.5px solid {TK['line']} !important; box-shadow: none !important; }}

/* Chat flutuante do Mr. Halley */
html body div.st-key-chat_flutuante_expander div[data-testid="stExpander"] {{
    background-color: {TK['surface']} !important;
    border: 2px solid {TK['border']} !important;
}}
html body div.st-key-chat_flutuante_expander div[data-testid="stExpander"] summary,
html body div.st-key-chat_flutuante_expander div[data-testid="stExpander"] summary * {{
    color: {TK['text']} !important;
    -webkit-text-fill-color: {TK['text']} !important;
}}
html body div.st-key-chat_flutuante_expander div[data-testid="stChatMessage"] {{ background-color: {TK['surface2']} !important; }}
/* Campo de digitação do chat */
div[data-testid="stChatInput"] {{
    background-color: {TK['input_bg']} !important;
    border: 1.5px solid {TK['border']} !important;
    border-radius: 12px !important;
}}
div[data-testid="stChatInput"] > div, div[data-testid="stChatInput"] div[data-baseweb="textarea"],
div[data-testid="stChatInput"] div[data-baseweb="base-input"] {{
    background-color: transparent !important;
    border: none !important;
}}
div[data-testid="stChatInput"] textarea {{
    background-color: transparent !important;
    color: {TK['input_text']} !important;
    -webkit-text-fill-color: {TK['input_text']} !important;
    caret-color: {TK['input_text']} !important;
}}
div[data-testid="stChatInput"] textarea::placeholder {{ color: {TK['placeholder']} !important; -webkit-text-fill-color: {TK['placeholder']} !important; opacity: 1 !important; }}
button[data-testid="stChatInputSubmitButton"] {{ background-color: {TK['btn_bg']} !important; border-radius: 8px !important; }}
button[data-testid="stChatInputSubmitButton"]:hover {{ background-color: {TK['btn_hover']} !important; }}
button[data-testid="stChatInputSubmitButton"] svg, button[data-testid="stChatInputSubmitButton"] svg * {{ fill: {TK['btn_text']} !important; color: {TK['btn_text']} !important; }}

/* Seta independente da fonte de ícones e do SVG nativo do Streamlit. */
html body button[data-testid="stChatInputSubmitButton"] {{
    position: relative !important;
}}
html body button[data-testid="stChatInputSubmitButton"] > * {{
    visibility: hidden !important;
}}
html body button[data-testid="stChatInputSubmitButton"]::after {{
    content: "";
    position: absolute;
    width: 19px;
    height: 19px;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    background: center / contain no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 20V4M5 11l7-7 7 7' fill='none' stroke='%23231F20' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
    pointer-events: none;
}}
html body button[data-testid="stChatInputSubmitButton"]:disabled::after {{ opacity: .45; }}

/* Mensagens do chat */
div[data-testid="stChatMessage"] {{
    background-color: {TK['surface2']} !important;
    border: 1px solid {TK['line']} !important;
    border-radius: 12px !important;
}}
div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] * {{
    color: {TK['text']} !important;
    -webkit-text-fill-color: {TK['text']} !important;
}}
div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] a {{ color: {TK['link']} !important; -webkit-text-fill-color: {TK['link']} !important; }}
html body div.st-key-chat_flutuante_expander div[data-testid="stExpander"] details,
html body div.st-key-chat_flutuante_expander div[data-testid="stExpander"] summary {{ background-color: {TK['surface']} !important; }}

/* Ícone de "concluídos" (✓) do cartão de métricas */
.metric-card .metric-icon-dark {{ background-color: {COR_BRONZE} !important; color: #E3C684 !important; -webkit-text-fill-color: #E3C684 !important; font-weight: 800 !important; font-size: 1.6rem !important; }}

/* Alternador de tema no canto superior direito */
.st-key-toggle_tema_box {{
    position: fixed !important;
    top: 12px !important;
    right: 220px !important;
    width: auto !important;
    z-index: 1000001 !important;
    background-color: {TK['surface']} !important;
    border: 1px solid {TK['border']} !important;
    border-radius: 999px !important;
    padding: 2px 14px !important;
}}
.st-key-toggle_tema_box label p, .st-key-toggle_tema_box label span {{
    color: {TK['text']} !important;
    -webkit-text-fill-color: {TK['text']} !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    margin: 0 !important;
}}
@media (max-width: 768px) {{
    .st-key-toggle_tema_box {{ right: 12px !important; top: 64px !important; }}
}}
</style>
"""
if st.session_state.get("logado", False):
    st.markdown(css_tema, unsafe_allow_html=True)
    # Alternador claro/escuro fixo no canto superior direito
    with st.container(key="toggle_tema_box"):
        _escuro = st.toggle("🌙 Modo escuro", value=(st.session_state["tema"] == "escuro"), key="toggle_tema")
    _novo_tema = "escuro" if _escuro else "claro"
    if _novo_tema != st.session_state["tema"]:
        st.session_state["tema"] = _novo_tema
        try:
            st.query_params["tema"] = _novo_tema
        except Exception:
            pass
        st.rerun()

def exibir_painel_pagamento_pro(origem):
    with st.container(border=True):
        st.markdown(f"""
            <div style='text-align: center; color: #31333F;'>
                <h2 style='color: {COR_BRONZE};'>💼 Pacote Pro - {NOME_SISTEMA}</h2>
                <p style='font-size: 1.4rem; font-weight: bold; color: {COR_OURO}; margin-bottom: 5px;'>R$ 299,00 / mês</p>
                <p style='font-style: italic; font-size: 0.9rem;'>Gestão completa para frotas que não podem parar.</p>
                <div style='text-align: left; background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin: 15px 0; border: 1px solid #ddd;'>
                    <p>✅ <b>Gestão Master:</b> Agenda e Cadastro de Manutenções ilimitados.</p>
                    <p>✅ <b>Equipe Total:</b> Acessos para motoristas e administradores sem limites.</p>
                    <p>✅ <b>Indicadores Inteligentes:</b> Gráficos de performance e Lead Time real.</p>
                    <p>✅ <b>Relatórios Ilimitados:</b> Exportação profissional em PDF e Excel.</p>
                </div>
                <p>Escaneie o QR Code abaixo no app do seu banco:</p>
            </div>
        """, unsafe_allow_html=True)
        _, col_qr, _ = st.columns([1, 1, 1])
        col_qr.image("https://i.postimg.cc/3Nn86MF0/QRcode.png", use_container_width=True)
        st.markdown("<p style='text-align: center;'><b>Chave Pix (Copie e Cole):</b></p>", unsafe_allow_html=True)
        st.code("3a7713a1-0a98-41b6-86b5-268c70cfe3f8")
        if st.button("❌ Minimizar detalhes", key=f"min_btn_{origem}"):
            st.session_state[f"show_pay_{origem}"] = False
            st.rerun()

@st.cache_resource(show_spinner=False)
def inicializar_banco():
    engine = get_engine()
    try:
        with engine.connect() as conn:
            conn.execute(text("CREATE TABLE IF NOT EXISTS tarefas (id SERIAL PRIMARY KEY, data TEXT, executor TEXT, prefixo TEXT, inicio_disp TEXT, fim_disp TEXT, descricao TEXT, area TEXT, tipo_os TEXT DEFAULT 'Corretiva', turno TEXT, realizado BOOLEAN DEFAULT FALSE, id_chamado INTEGER, origem TEXT, empresa_id TEXT)"))
            conn.execute(text("CREATE TABLE IF NOT EXISTS chamados (id SERIAL PRIMARY KEY, motorista TEXT, prefixo TEXT, descricao TEXT, data_solicitacao TEXT, status TEXT DEFAULT 'Pendente', empresa_id TEXT)"))
            conn.execute(text("ALTER TABLE tarefas ADD COLUMN IF NOT EXISTS numero_os INTEGER"))
            conn.execute(text("ALTER TABLE tarefas ADD COLUMN IF NOT EXISTS tipo_os TEXT DEFAULT 'Corretiva'"))
            conn.execute(text("ALTER TABLE tarefas ADD COLUMN IF NOT EXISTS plano_id INTEGER"))
            conn.execute(text("CREATE TABLE IF NOT EXISTS planos_master (id SERIAL PRIMARY KEY, empresa_id TEXT NOT NULL, nome_plano TEXT NOT NULL, tipo_os TEXT NOT NULL, prefixo TEXT NOT NULL, tipo_criterio TEXT DEFAULT 'Dias', intervalo_valor INTEGER DEFAULT 30, area TEXT DEFAULT 'Mecânica')"))
            conn.execute(text("CREATE TABLE IF NOT EXISTS servicos_plano (id SERIAL PRIMARY KEY, plano_id INTEGER NOT NULL, descricao_servico TEXT NOT NULL, retorna_valor BOOLEAN DEFAULT FALSE, min_toleravel NUMERIC, max_toleravel NUMERIC)"))
            conn.execute(text("CREATE TABLE IF NOT EXISTS medidores_frota (id SERIAL PRIMARY KEY, empresa_id TEXT NOT NULL, prefixo TEXT NOT NULL, data_leitura DATE NOT NULL, horimetro NUMERIC DEFAULT 0, odometro NUMERIC DEFAULT 0)"))
            conn.execute(text("CREATE TABLE IF NOT EXISTS empresa (id SERIAL PRIMARY KEY, nome TEXT NOT NULL, email TEXT UNIQUE NOT NULL, senha TEXT NOT NULL, data_cadastro DATE DEFAULT CURRENT_DATE, status_assinatura TEXT DEFAULT 'trial', data_expiracao DATE DEFAULT (CURRENT_DATE + INTERVAL '7 days'))"))
            conn.execute(text("CREATE TABLE IF NOT EXISTS usuarios (id SERIAL PRIMARY KEY, login TEXT NOT NULL, senha TEXT NOT NULL, perfil TEXT DEFAULT 'motorista', empresa_id TEXT NOT NULL, UNIQUE(login, empresa_id))"))
            try: conn.execute(text("ALTER TABLE tarefas ADD COLUMN IF NOT EXISTS empresa_id TEXT DEFAULT 'U2T_MATRIZ'"))
            except Exception: pass
            try: conn.execute(text("ALTER TABLE chamados ADD COLUMN IF NOT EXISTS empresa_id TEXT DEFAULT 'U2T_MATRIZ'"))
            except Exception: pass
            conn.commit()
    except Exception: pass

def obter_medidor_proximo(engine, emp_id, prefixo, data_os):
    try:
        with engine.connect() as conn:
            query = text("""
                SELECT horimetro, odometro, ABS(data_leitura - CAST(:dt AS DATE)) as diff_dias
                FROM medidores_frota 
                WHERE empresa_id = :eid AND prefixo = :pref
                ORDER BY diff_dias ASC, data_leitura DESC
                LIMIT 1
            """)
            res = conn.execute(query, {"eid": str(emp_id), "pref": str(prefixo), "dt": str(data_os)}).fetchone()
            if res:
                return float(res[0] or 0), float(res[1] or 0)
    except Exception:
        pass
    return 0.0, 0.0

def to_excel_native(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Manutencoes')
    return output.getvalue()

@st.cache_data(show_spinner=False)
def gerar_pdf_periodo(df_periodo, data_inicio, data_fim):
    pdf = FPDF()
    pdf.add_page()
    
    pdf.set_font("Arial", "B", 22)
    pdf.set_text_color(74, 60, 49) 
    pdf.cell(6, 10, "U", ln=0)     
    pdf.set_text_color(197, 160, 89) 
    pdf.cell(40, 10, "1Y", ln=0)
    
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(144, 10, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}", ln=1, align="R")
    
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(74, 60, 49)
    pdf.cell(190, 10, f"RELATORIO DE MANUTENCAO - {NOME_SISTEMA.upper()}", ln=True, align="C")
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(190, 8, f"Periodo: {data_inicio.strftime('%d/%m/%Y')} ate {data_fim.strftime('%d/%m/%Y')}", ln=True, align="C")
    pdf.ln(5)
    
    if not df_periodo.empty and 'data' in df_periodo.columns:
        for d_process in sorted(df_periodo['data'].unique(), reverse=True):
            d_formatada = pd.to_datetime(d_process).strftime('%d/%m/%Y')
            pdf.set_font("Arial", "B", 11); pdf.set_fill_color(240, 240, 240)
            pdf.cell(190, 8, f" DATA: {d_formatada}", ln=True, fill=True)
            
            for area in ORDEM_AREAS:
                df_area = df_periodo[(df_periodo['data'] == d_process) & (df_periodo['area'] == area)]
                if not df_area.empty:
                    pdf.set_font("Arial", "B", 9); pdf.set_text_color(197, 160, 89)
                    pdf.cell(190, 7, f" Setor: {area}", ln=True)
                    
                    pdf.set_font("Arial", "B", 8); pdf.set_text_color(50); pdf.set_fill_color(230, 230, 230)
                    pdf.cell(20, 6, "Prefixo", 1, 0, 'C', True)
                    pdf.cell(35, 6, "Executor", 1, 0, 'C', True)
                    pdf.cell(40, 6, "Disponibilidade", 1, 0, 'C', True)
                    pdf.cell(95, 6, "Descricao", 1, 1, 'C', True)
                    
                    pdf.set_font("Arial", "", 7); pdf.set_text_color(0)
                    for _, row in df_area.iterrows():
                        pdf.cell(20, 6, str(row['prefixo']), 1, 0, 'C')
                        pdf.cell(35, 6, str(row['executor'])[:20], 1, 0, 'C')
                        pdf.cell(40, 6, f"{row['inicio_disp']} - {row['fim_disp']}", 1, 0, 'C')
                        pdf.cell(95, 6, str(row['descricao'])[:75], 1, 1, 'L')
                    pdf.ln(2)
                
    return bytes(pdf.output())

if "logado" not in st.session_state:
    st.session_state["logado"] = False

if "perfil" not in st.session_state:
    st.session_state["perfil"] = "motorista"

if "usuario_ativo" not in st.session_state:
    st.session_state["usuario_ativo"] = ""

if not st.session_state["logado"]:
    # A tela de carregamento é criada no navegador no instante do clique,
    # antes de o Streamlit iniciar autenticação, conexão e renderização.
    components.html("""
    <script>
    (function () {
      const doc = window.parent.document;
      const old = doc.getElementById('uy-login-loading-overlay');
      if (old) old.remove();
      if (!doc.__uyLoginOverlayListener) {
        doc.__uyLoginOverlayListener = true;
        doc.addEventListener('click', function(ev) {
          const btn = ev.target.closest('button');
          if (!btn || !/^(acessar|entrar)(\\s|$)/i.test((btn.innerText || '').trim())) return;
          if (doc.getElementById('uy-login-loading-overlay')) return;
          const overlay = doc.createElement('div');
          overlay.id = 'uy-login-loading-overlay';
          overlay.style.cssText = 'position:fixed;inset:0;z-index:2147483646;background:#301905;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#E3C684;font-family:Georgia,serif;letter-spacing:2px;';
          overlay.innerHTML = '<div style="font-size:26px;font-weight:bold">UPDATED YESTERDAY</div><div style="font-size:17px;margin-top:15px;letter-spacing:1px">Carregando seu painel...</div>';
          doc.body.appendChild(overlay);
          window.parent.setTimeout(() => overlay.remove(), 15000);
        }, true);
      }
    })();
    </script>
    """, height=0)
    _, col_login, _ = st.columns([1.2, 1, 1.2])
    with col_login:
        st.markdown(f"""
            <div style='text-align: center; margin-bottom: 5px; position: relative; top: -100px;'>
                <div class='logo-container-circular' style='width: 90px; height: 90px;'>
                </div>
                <p class='login-brand-title'>UPDATED YESTERDAY</p>
                <p style='text-align: center; font-style: italic; color: #F7F5F0; text-shadow: 0 1px 3px rgba(0,0,0,0.6); margin: 4px 0 30px 0; font-size: 0.85rem;'>{SLOGAN}</p>
            </div>
        """, unsafe_allow_html=True)
        
        aba = st.radio("Selecione uma opção", ["Acessar", "Criar Conta"], horizontal=True, label_visibility="collapsed")
        
        if aba == "Acessar":
            with st.container(border=True):
                user_input = st.text_input("E-mail ou Usuário", key="u_log").lower().strip()
                pw_input = st.text_input("Senha", type="password", key="p_log").strip()
                
                if st.button(f"Acessar {NOME_SISTEMA}", use_container_width=True, type="primary"):
                    if user_input and pw_input:
                        engine = get_engine()
                        inicializar_banco()
                        
                        if user_input == "bruno":
                            try:
                                with engine.connect() as conn:
                                    check_user = conn.execute(text("SELECT id, senha FROM usuarios WHERE LOWER(login) = 'bruno'")).fetchone()
                                    if check_user:
                                        if not verificar_senha(pw_input, str(check_user[1])):
                                            hash_novo = gerar_hash_senha(pw_input)
                                            conn.execute(text("UPDATE usuarios SET senha = :p, perfil = 'admin', empresa_id = 'U2T_MATRIZ' WHERE LOWER(login) = 'bruno'"), {"p": hash_novo})
                                            conn.commit()
                                    else:
                                        hash_novo = gerar_hash_senha(pw_input)
                                        conn.execute(text("INSERT INTO usuarios (login, senha, perfil, empresa_id) VALUES ('bruno', :p, 'admin', 'U2T_MATRIZ')"), {"p": hash_novo})
                                        conn.commit()
                            except Exception:
                                pass

                        with engine.connect() as conn:
                            empresa = conn.execute(
                                text("""
                                    SELECT id, nome, senha FROM empresa 
                                    WHERE LOWER(TRIM(email)) = LOWER(TRIM(:u)) 
                                       OR LOWER(TRIM(nome)) = LOWER(TRIM(:u))
                                """), 
                                {"u": user_input}
                            ).fetchone()
                        
                        if empresa and verificar_senha(pw_input, str(empresa[2])):
                            if not str(empresa[2]).startswith("pbkdf2_sha256$"):
                                try:
                                    with engine.connect() as conn:
                                        conn.execute(text("UPDATE empresa SET senha = :p WHERE id = :id"), {"p": gerar_hash_senha(pw_input), "id": int(empresa[0])})
                                        conn.commit()
                                except Exception:
                                    pass

                            st.session_state["_painel_carregado"] = False
                            st.session_state["logado"] = True
                            st.session_state["empresa"] = empresa[1]
                            st.session_state["perfil"] = "admin"
                            st.session_state["usuario_ativo"] = user_input
                            st.success("✅ Login efetuado com sucesso!")
                            st.rerun()
                        
                        else:
                            with engine.connect() as conn:
                                usuario = conn.execute(
                                    text("""
                                        SELECT id, empresa_id, perfil, senha FROM usuarios 
                                        WHERE LOWER(TRIM(login)) = LOWER(TRIM(:u))
                                    """), 
                                    {"u": user_input}
                                ).fetchone()
                                
                            if usuario and verificar_senha(pw_input, str(usuario[3])):
                                if not str(usuario[3]).startswith("pbkdf2_sha256$"):
                                    try:
                                        with engine.connect() as conn:
                                            conn.execute(text("UPDATE usuarios SET senha = :p WHERE id = :id"), {"p": gerar_hash_senha(pw_input), "id": int(usuario[0])})
                                            conn.commit()
                                    except Exception:
                                        pass

                                st.session_state["_painel_carregado"] = False
                                st.session_state["logado"] = True
                                st.session_state["empresa"] = usuario[1]
                                st.session_state["perfil"] = usuario[2]
                                st.session_state["usuario_ativo"] = user_input
                                st.success("✅ Login efetuado com sucesso!")
                                st.rerun()
                            else:
                                st.error("❌ Usuário ou senha incorretos.")
                    else:
                        st.warning("⚠️ Preencha todos os campos para acessar.")
                        
        elif aba == "Criar Conta":
            with st.container(border=True):
                st.markdown(f"<h4 style='color:{COR_BRONZE}'>🚀 7 Dias Grátis</h4>", unsafe_allow_html=True)
                n_emp = st.text_input("Nome da Empresa").strip()
                n_ema = st.text_input("E-mail Corporativo").lower().strip()
                n_sen = st.text_input("Senha", type="password").strip()
                
                if st.button("Criar minha conta agora", use_container_width=True, type="primary"):
                    if n_emp and n_ema and n_sen:
                        try:
                            engine = get_engine()
                            inicializar_banco()
                            expira = datetime.now().date() + timedelta(days=7)
                            senha_protegida = gerar_hash_senha(n_sen)
                            with engine.connect() as conn:
                                conn.execute(text("INSERT INTO empresa (nome, email, senha, data_expiracao) VALUES (:n, :e, :s, :d)"), 
                                             {"n": n_emp, "e": n_ema, "s": senha_protegida, "d": expira})
                                conn.commit()
                            st.success("✅ Conta criada com proteção PBKDF2! Agora faça login na aba 'Acessar'.")
                        except Exception:
                            st.error("Este e-mail já está cadastrado.")
                    else:
                        st.warning("Preencha todos os campos.")

else:
    engine = get_engine()
    inicializar_banco()
    try:
        _iniciar_logistica_uma_vez()
    except Exception:
        pass
    _sincronizar_filtros()
    emp_id = st.session_state["empresa"] 
    usuario_ativo = st.session_state.get("usuario_ativo", "")
    
    if st.session_state["perfil"] == "admin" and usuario_ativo != "bruno":
        with engine.connect() as conn:
            dados_exp = conn.execute(text("SELECT data_expiracao, status_assinatura FROM empresa WHERE nome = :n"), {"n": emp_id}).fetchone()
        if dados_exp and dados_exp[1] == 'trial':
            hoje_dt = datetime.now().date()
            data_exp_dt = pd.to_datetime(dados_exp[0]).date()
            dias_rest = (data_exp_dt - hoje_dt).days
            if 0 <= dias_rest <= 2:
                with st.warning(f"📢 **Atenção:** Seu acesso expira em {dias_rest} dias ({data_exp_dt.strftime('%d/%m/%Y')})."):
                    if st.button("Renove agora a sua assinatura", key="renov_btn_banner", type="primary"):
                        st.session_state["show_pay_banner"] = True
                    if st.session_state.get("show_pay_banner"):
                        exibir_painel_pagamento_pro("banner")
    
    if st.session_state["perfil"] == "motorista":
        opcoes = ["✍  Abrir Solicitação", "📋  Status"]
    elif st.session_state["perfil"] == "logistica":
        opcoes = [
            "🚛  Solicitações de Janelas",
            "◰  Agenda Principal",
            "🕮  Manual do Sistema"
        ]
    else:
        opcoes = [
            "⌂  Dashboard",
            "◰  Agenda Principal",
            "🗎  Cadastro Direto",
            "⚡  Alimentar Horímetros/Odômetros",
            "🗀  Chamados Oficina",
            "🚛  Solicitações de Janelas",
            "🗩  Chat Mr. Halley",
            "⧖  OSs Pendentes",
            "✓  OSs Concluídas",
            "🗠  Indicadores",
            "🕮  Manual do Sistema"
        ]
        
        if usuario_ativo == "bruno":
            opcoes.insert(8, "👥  Minha Equipe")
            opcoes.append("★  Gestão Master")

    if "opcao_selecionada" not in st.session_state or st.session_state.opcao_selecionada not in opcoes:
        st.session_state.opcao_selecionada = opcoes[0]
    
    if "radio_key" not in st.session_state:
        st.session_state.radio_key = 0

    def set_nav(target):
        for op in opcoes:
            if target.split()[-1] in op:
                st.session_state.opcao_selecionada = op
                break
        else:
            st.session_state.opcao_selecionada = target
        st.session_state.radio_key += 1

    if "nav" in st.query_params:
        nav_req = st.query_params.get("nav")
        if nav_req:
            set_nav(nav_req)
            del st.query_params["nav"]
            st.rerun()

    IDIOMAS_DISPONIVEIS = ["Português", "English", "Español"]
    TRADUCOES_INTERFACE = {
        "Português": {
            "Ajuda": "Ajuda", "Idioma": "Idioma", "Notificações": "Notificações",
            "NAVEGAÇÃO": "NAVEGAÇÃO", "Buscar veículo, OS, motorista ou serviço...": "Buscar veículo, OS, motorista ou serviço...",
            "Abrir manual": "Abrir Manual do Sistema", "Abrir chat": "Abrir Chat Mr. Halley",
            "Aplicar idioma": "Aplicar idioma", "OSs atrasadas": "OSs atrasadas",
            "chamados pendentes": "chamados pendentes", "Ver OSs atrasadas": "Ver OSs atrasadas",
            "Avaliar chamados": "Avaliar chamados", "Nenhuma notificação nova.": "Nenhuma notificação nova."
        },
        "English": {
            "Ajuda": "Help", "Idioma": "Language", "Notificações": "Notifications",
            "NAVEGAÇÃO": "NAVIGATION", "Buscar veículo, OS, motorista ou serviço...": "Search vehicle, WO, driver or service...",
            "Abrir manual": "Open System Manual", "Abrir chat": "Open Mr. Halley Chat",
            "Aplicar idioma": "Apply language", "OSs atrasadas": "Overdue work orders",
            "chamados pendentes": "pending driver requests", "Ver OSs atrasadas": "View overdue WOs",
            "Avaliar chamados": "Review requests", "Nenhuma notificação nova.": "No new notifications."
        },
        "Español": {
            "Ajuda": "Ayuda", "Idioma": "Idioma", "Notificações": "Notificaciones",
            "NAVEGACIÓN": "NAVEGACIÓN", "Buscar veículo, OS, motorista ou serviço...": "Buscar vehículo, OT, conductor o servicio...",
            "Abrir manual": "Abrir manual del sistema", "Abrir chat": "Abrir chat del Sr. Halley",
            "Aplicar idioma": "Aplicar idioma", "OSs atrasadas": "OT atrasadas",
            "chamados pendentes": "solicitudes pendientes", "Ver OSs atrasadas": "Ver OT atrasadas",
            "Avaliar chamados": "Evaluar solicitudes", "Nenhuma notificação nova.": "No hay notificaciones nuevas."
        }
    }
    TRADUCOES_NAVEGACAO = {
        "⌂  Dashboard": {"English": "⌂  Dashboard", "Español": "⌂  Panel"},
        "◰  Agenda Principal": {"English": "◰  Main Schedule", "Español": "◰  Agenda Principal"},
        "🗎  Cadastro Direto": {"English": "🗎  Direct Registration", "Español": "🗎  Registro Directo"},
        "🗀  Chamados Oficina": {"English": "🗀  Workshop Requests", "Español": "🗀  Solicitudes de Taller"},
        "🚛  Solicitações de Janelas": {"English": "🚛  Window Requests", "Español": "🚛  Solicitudes de Ventanas"},
        "🗩  Chat Mr. Halley": {"English": "🗩  Mr. Halley Chat", "Español": "🗩  Chat del Sr. Halley"},
        "⧖  OSs Pendentes": {"English": "⧖  Pending WOs", "Español": "⧖  OT Pendientes"},
        "✓  OSs Concluídas": {"English": "✓  Completed WOs", "Español": "✓  OT Concluidas"},
        "🗠  Indicadores": {"English": "🗠  Indicators", "Español": "🗠  Indicadores"},
        "🕮  Manual do Sistema": {"English": "🕮  System Manual", "Español": "🕮  Manual del Sistema"},
        "👥  Minha Equipe": {"English": "👥  My Team", "Español": "👥  Mi Equipo"},
        "★  Gestão Master": {"English": "★  Master Management", "Español": "★  Gestión Master"},
        "✍  Abrir Solicitação": {"English": "✍  Open Request", "Español": "✍  Abrir Solicitud"},
        "📋  Status": {"English": "📋  Status", "Español": "📋  Estado"}
    }
    if "idioma_atual" not in st.session_state:
        st.session_state.idioma_atual = "Português"

    def tr(chave):
        return TRADUCOES_INTERFACE.get(st.session_state.idioma_atual, {}).get(chave, chave)

    def traduzir_nav(opcao):
        return TRADUCOES_NAVEGACAO.get(opcao, {}).get(st.session_state.idioma_atual, opcao)

    def listar_alertas_preventivas():
        """Alertas por veículo/plano a partir dos Planos Master e leituras existentes.

        Horímetro/odômetro: saldo até o próximo múltiplo do intervalo,
        tomando como referência a última preventiva concluída quando disponível.
        Dias: última preventiva concluída + periodicidade; sem histórico,
        a data de cadastro não é conhecida e não se inventa vencimento.
        """
        if st.session_state.get("perfil") not in PERFIS_PCM:
            return []
        planos = carregar_planos_master_empresa(emp_id)
        if planos.empty:
            return []
        medidores = carregar_medidores_empresa(emp_id)
        tarefas = carregar_tarefas_empresa(emp_id)
        # Uma janela pendente, remarcada ou aprovada já encaminha a preventiva.
        # Não considerar solicitações recusadas/canceladas nem janelas antigas concluídas.
        janelas_ativas = pd.read_sql(text("""
            SELECT prefixo, descricao, status, data_sugerida, data_aprovada, id_tarefa
            FROM solicitacoes_logistica
            WHERE empresa_id = :eid AND tipo_solicitacao = 'preventiva'
              AND status IN ('Pendente', 'Remarcada', 'Aprovada')
        """), engine, params={"eid": str(emp_id)})
        hoje = datetime.now().date()
        alertas = []
        for _, plano in planos.iterrows():
            criterio = str(plano.get("tipo_criterio", ""))
            if criterio not in ("Dias", "Horímetro", "Odômetro"):
                continue
            try:
                intervalo = float(plano["intervalo_valor"])
                if intervalo <= 0:
                    continue
            except (TypeError, ValueError):
                continue
            nome = str(plano["nome_plano"])
            for prefixo in [x.strip() for x in str(plano.get("prefixo", "")).split(",") if x.strip()]:
                # Associa pela identificação do veículo e pelo nome exato do plano
                # no campo preenchido automaticamente pelo botão da notificação.
                # Para solicitações aprovadas, mantém o alerta oculto enquanto
                # a OS vinculada ainda estiver aberta.
                janela_em_andamento = False
                if not janelas_ativas.empty:
                    candidatas = janelas_ativas[
                        janelas_ativas["prefixo"].astype(str).str.casefold().eq(prefixo.casefold())
                        & janelas_ativas["descricao"].fillna("").astype(str).str.strip().str.casefold().eq(
                            f"Plano preventivo: {nome}".casefold())
                    ]
                    for _, janela in candidatas.iterrows():
                        if janela["status"] in ("Pendente", "Remarcada"):
                            janela_em_andamento = True
                            break
                        if janela["status"] == "Aprovada":
                            tarefa_id = janela.get("id_tarefa")
                            if pd.notna(tarefa_id) and not tarefas.empty:
                                os_vinculada = tarefas[tarefas["id"].eq(int(tarefa_id))]
                                if not os_vinculada.empty and not bool(os_vinculada.iloc[0]["realizado"]):
                                    janela_em_andamento = True
                                    break
                if janela_em_andamento:
                    continue
                historico = tarefas[
                    tarefas["prefixo"].astype(str).str.casefold().eq(prefixo.casefold())
                    & tarefas["descricao"].fillna("").astype(str).str.contains(nome, case=False, regex=False)
                ] if not tarefas.empty else pd.DataFrame()
                concluidas = historico[historico["realizado"].fillna(False).astype(bool)] if not historico.empty else pd.DataFrame()
                if not concluidas.empty:
                    concluidas = concluidas.sort_values("data", ascending=False)
                leituras = medidores[medidores["prefixo"].astype(str).str.casefold().eq(prefixo.casefold())] if not medidores.empty else pd.DataFrame()
                saldo = None
                if criterio == "Dias":
                    if concluidas.empty:
                        continue  # sem data de última execução, não há base confiável
                    ultima = pd.to_datetime(concluidas.iloc[0]["data"], errors="coerce")
                    if pd.isna(ultima):
                        continue
                    saldo = (ultima.date() + timedelta(days=int(intervalo)) - hoje).days
                    unidade = "dia" if abs(saldo) == 1 else "dias"
                else:
                    campo = "horimetro" if criterio == "Horímetro" else "odometro"
                    valores = pd.to_numeric(leituras[campo], errors="coerce").dropna() if not leituras.empty else pd.Series(dtype=float)
                    if valores.empty:
                        continue  # não mostrar saldo fictício sem leitura
                    atual = float(valores.iloc[0])
                    if atual < 0:
                        continue
                    ultima_base = None
                    for _, os_row in concluidas.iterrows():
                        descricao = str(os_row.get("descricao", ""))
                        rotulo = "Horímetro" if criterio == "Horímetro" else "Odômetro"
                        match = re.search(rf"{rotulo}:\s*([\d.,]+)", descricao, re.I)
                        if match:
                            try:
                                ultima_base = float(match.group(1).replace(",", "."))
                                break
                            except ValueError:
                                pass
                    if ultima_base is not None and atual >= ultima_base:
                        # Primeira meta após a última preventiva executada.
                        proxima = ultima_base + intervalo
                        saldo = proxima - atual
                    else:
                        # Sem histórico: referência nos múltiplos da periodicidade.
                        resto = atual % intervalo
                        saldo = intervalo - resto if resto else intervalo
                    unidade = "h de horímetro" if criterio == "Horímetro" else "km no odômetro"
                # Limite de alerta: até 5 dias ou últimos 20% do intervalo.
                limite = 5 if criterio == "Dias" else intervalo * 0.20
                if saldo > limite:
                    continue
                numero = f"{abs(saldo):,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
                if numero.endswith(",0"):
                    numero = numero[:-2]
                if saldo < 0:
                    saldo_texto = f"Vencido há {numero} {unidade}"
                elif saldo == 0:
                    saldo_texto = "Vence hoje" if criterio == "Dias" else "Limite de manutenção atingido"
                else:
                    saldo_texto = f"Faltam {numero} {unidade}"
                alertas.append({"plano": nome, "prefixo": prefixo, "criterio": criterio,
                                "saldo": saldo, "saldo_texto": saldo_texto})
        return sorted(alertas, key=lambda x: x["saldo"])

    def obter_notificacoes_header():
        qtd_atrasadas = 0
        qtd_chamados = 0
        qtd_preventivas = 0
        qtd_logistica = 0
        try:
            hoje_header = str(datetime.now().date())
            limite_alerta = str(datetime.now().date() + timedelta(days=5))
            with engine.connect() as conn:
                qtd_atrasadas = conn.execute(
                    text("SELECT COUNT(*) FROM tarefas WHERE data < :hoje AND realizado = FALSE AND empresa_id = :eid"),
                    {"hoje": hoje_header, "eid": str(emp_id)}
                ).scalar() or 0
                
                if st.session_state.get("perfil") == "admin":
                    qtd_chamados = conn.execute(
                        text("SELECT COUNT(*) FROM chamados WHERE status = 'Pendente' AND empresa_id = :eid"),
                        {"eid": str(emp_id)}
                    ).scalar() or 0
                    
                    # Alertas vêm dos Planos Master efetivamente cadastrados.
        except Exception:
            pass
        qtd_preventivas = len(alertas_preventivas_header)
        qtd_logistica = contar_pendencias_logistica(engine, emp_id, st.session_state.get("perfil"))
        return int(qtd_atrasadas), int(qtd_chamados), int(qtd_preventivas), int(qtd_logistica)

    with st.sidebar:
        st.markdown(f"""
            <div style='text-align: center; margin-top: -1.2rem; padding: 0 0 2px 0;'>
                <div class='logo-container-circular' style='width: 90px; height: 90px;'>
                    <img src='{_logo_lateral()}' class='logo-img-crop' alt='Updated Yesterday'>
                </div>
                <p class='brand-title-gold'>UPDATED YESTERDAY</p>
                <p style='color: #E6DFD3; font-size: 0.75rem; margin: 2px 0 20px 0; text-align: center;'>{SLOGAN}</p>
            </div>
        """, unsafe_allow_html=True)
        st.divider()
        
        st.markdown(f"<div class='sidebar-nav-title'>{tr('NAVEGAÇÃO')}</div>", unsafe_allow_html=True)

        for indice, opcao in enumerate(opcoes):
            st.button(
                traduzir_nav(opcao),
                key=f"nav_btn_{indice}_{st.session_state.radio_key}",
                type="primary" if opcao == st.session_state.opcao_selecionada else "secondary",
                use_container_width=True,
                on_click=set_nav,
                args=(opcao,)
            )
            
            # Se for Cadastro Direto e estiver selecionado, exibe os subitens com recuo e setinha orientadora
            if opcao == "🗎  Cadastro Direto" and st.session_state.opcao_selecionada == "🗎  Cadastro Direto":
                sub_opcoes_sidebar = [
                    ("↳ 📝 Agendamento Direto", 0), 
                    ("↳ 📚 Gerenciar Planos Master", 1), 
                    ("↳ ⚡ Gerar OS em Lote (Planos)", 2)
                ]
                for so_label, so_idx in sub_opcoes_sidebar:
                    is_active_sub = st.session_state.get("sub_aba_idx", 0) == so_idx
                    if st.button(so_label, key=f"sidebar_sub_nav_{so_idx}", use_container_width=True, type="primary" if is_active_sub else "secondary"):
                        st.session_state.opcao_selecionada = "🗎  Cadastro Direto"
                        st.session_state.sub_aba_idx = so_idx
                        st.rerun()
        
        st.markdown("""
            <div style='margin-top: 3px; background: rgba(197, 160, 89, 0.08); border: 1px solid #C5A059; border-radius: 8px; padding: 8px 10px; margin-bottom: 4px;'>
                <p style='margin:0; font-weight:700; color:#C5A059; font-size:0.82rem;'>💬 Chat com Mr. Halley</p>
                <p style='margin:2px 0 0 0; font-size:0.72rem; color:#DDD;'>Estamos online para ajudar!</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
            <div style='margin-top: 20px; padding-top: 4px; border-top: 1px solid rgba(197, 160, 89, 0.2);'>
                <p style='margin: 0 0 25px 0; font-size: 0.8rem; line-height: 1.15;'>
                    🏢 <b>{emp_id}</b> | 👤 <b>{st.session_state['perfil'].capitalize()}</b> ({usuario_ativo})
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("Sair da Conta", type="primary", use_container_width=True): 
            st.session_state["logado"] = False
            st.rerun()

    st.markdown("<div class='top-fixed-section'>", unsafe_allow_html=True)
    
    try:
        alertas_preventivas_header = listar_alertas_preventivas()
    except Exception as erro_alertas:
        alertas_preventivas_header = []
        st.caption(f"Não foi possível consultar os vencimentos preventivos: {erro_alertas}")
    qtd_atrasadas_header, qtd_chamados_header, qtd_preventivas_header, qtd_logistica_header = obter_notificacoes_header()
    total_notificacoes_header = qtd_atrasadas_header + qtd_chamados_header + qtd_preventivas_header + qtd_logistica_header
    
    c_srch, c_help, c_lang, c_notify = st.columns([0.54, 0.16, 0.14, 0.16])

    with c_srch:
        st.text_input(
            "Buscar...",
            placeholder=f"🔍 {tr('Buscar veículo, OS, motorista ou serviço...')}",
            label_visibility="collapsed"
        )

    with c_help:
        with st.popover(f"❔ {tr('Ajuda')}", use_container_width=True):
            st.markdown(f"### ❔ {tr('Ajuda')}")
            st.caption("Acesse o manual da plataforma ou converse com o Mr. Halley para uma primeira triagem.")
            if st.button(f"📖 {tr('Abrir manual')}", key="header_help_manual", use_container_width=True):
                set_nav("Manual do Sistema")
                st.rerun()
            if st.button(f"💬 {tr('Abrir chat')}", key="header_help_chat", use_container_width=True):
                st.session_state.chat_aberto_usuario = True
                set_nav("Chat Mr. Halley")
                st.rerun()

    with c_lang:
        with st.popover(f"🌐 {tr('Idioma')}", use_container_width=True):
            idioma_selecionado = st.selectbox(
                tr("Idioma"),
                IDIOMAS_DISPONIVEIS,
                index=IDIOMAS_DISPONIVEIS.index(st.session_state.idioma_atual),
                key="header_idioma_selecao"
            )
            if idioma_selecionado != st.session_state.idioma_atual:
                st.session_state.idioma_atual = idioma_selecionado
                st.rerun()
            st.caption(tr("Aplicar idioma"))

    with c_notify:
        rotulo_notificacao = f"🔔 {total_notificacoes_header}" if total_notificacoes_header else "🔔"
        with st.popover(rotulo_notificacao, use_container_width=True):
            st.markdown(f"### 🔔 {tr('Notificações')}")
            if qtd_atrasadas_header:
                st.warning(f"⚠️ {qtd_atrasadas_header} {tr('OSs atrasadas')}.")
                if st.button(f"📅 {tr('Ver OSs atrasadas')}", key="header_overdue", use_container_width=True):
                    set_nav("OSs Pendentes")
                    st.rerun()
            if qtd_chamados_header:
                st.info(f"📥 {qtd_chamados_header} {tr('chamados pendentes')}.")
                if st.button(f"📥 {tr('Avaliar chamados')}", key="header_calls", use_container_width=True):
                    set_nav("Chamados Oficina")
                    st.rerun()
            if qtd_preventivas_header:
                st.warning(f"🔧 {qtd_preventivas_header} preventiva(s) próximas do vencimento ou vencidas.")
                for indice, alerta in enumerate(alertas_preventivas_header):
                    with st.container(border=True):
                        st.markdown(f"**🔧 {alerta['plano']}**")
                        st.caption(f"Veículo: {alerta['prefixo']} · Critério: {alerta['criterio']}")
                        st.write(f"⏳ **{alerta['saldo_texto']}**")
                        if st.button("🚛 Solicitar janela à Logística", key=f"header_prev_janela_{indice}",
                                     use_container_width=True):
                            st.session_state["_preventiva_para_logistica"] = dict(alerta)
                            st.session_state["_logistica_ir_para"] = "➕ Nova solicitação"
                            set_nav("Solicitações de Janelas")
                            st.rerun()
            if qtd_logistica_header:
                if st.session_state.get("perfil") == "logistica":
                    st.warning(f"🚛 {qtd_logistica_header} solicitação(ões) aguardando a sua decisão.")
                else:
                    st.info(f"🚛 {qtd_logistica_header} nova(s) data(s) proposta(s) pela Logística aguardando seu aceite.")
                if st.button("🚛 Abrir Solicitações de Janelas", key="header_logistica", use_container_width=True):
                    set_nav("Solicitações de Janelas")
                    st.rerun()
            if not total_notificacoes_header:
                st.success(tr("Nenhuma notificação nova."))

    cards_acesso = [
        {"alvo": "Dashboard", "icone": "⌂", "titulo": "Dashboard", "descricao": "Visão geral da operação e dos principais indicadores."},
        {"alvo": "Agenda Principal", "icone": "◰", "titulo": "Agenda Principal", "descricao": "Controle de janelas de box e manutenções programadas."},
        {"alvo": "Cadastro Direto", "icone": "🗎", "titulo": "Cadastro Direto", "descricao": "Agendamento de preventivas e revisões periódicas."},
        {"alvo": "Chamados Oficina", "icone": "🗀", "titulo": "Chamados Oficina", "descricao": "Triagem técnica e diagnósticos com o Mr. Halley."},
        {"alvo": "Solicitações de Janelas", "icone": "🚛", "titulo": "Solicitações de Janelas", "descricao": "Paradas urgentes, preventivas, intervenções programadas e reformas com a Logística."},
        {"alvo": "Chat Mr. Halley", "icone": "🗩", "titulo": "Chat Mr. Halley", "descricao": "Primeira triagem de dúvidas técnicas e abertura de OS."},
        {"alvo": "OSs Pendentes", "icone": "⧖", "titulo": "OSs Pendentes", "descricao": "Acompanhe serviços que ainda aguardam conclusão."},
        {"alvo": "OSs Concluídas", "icone": "✓", "titulo": "OSs Concluídas", "descricao": "Consulte o histórico de serviços finalizados."},
        {"alvo": "Indicadores", "icone": "🗠", "titulo": "Indicadores", "descricao": "Visualize métricas e desempenho da manutenção."},
        {"alvo": "Manual do Sistema", "icone": "🕮", "titulo": "Manual do Sistema", "descricao": "Consulte o guia operacional completo da plataforma."}
    ]
    if usuario_ativo == "bruno":
        cards_acesso.extend([
            {"alvo": "Minha Equipe", "icone": "👥", "titulo": "Minha Equipe", "descricao": "Gerencie usuários, perfis e acessos da empresa."},
            {"alvo": "Gestão Master", "icone": "★", "titulo": "Gestão Master", "descricao": "Acesse os recursos administrativos avançados."}
        ])
    if st.session_state["perfil"] == "motorista":
        cards_acesso = [
            {"alvo": "Abrir Solicitação", "icone": "✍", "titulo": "Abrir Solicitação", "descricao": "Registre uma nova necessidade para a oficina."},
            {"alvo": "Status", "icone": "📋", "titulo": "Status", "descricao": "Acompanhe o andamento das suas solicitações."}
        ]
    elif st.session_state["perfil"] == "logistica":
        cards_acesso = [
            {"alvo": "Solicitações de Janelas", "icone": "🚛", "titulo": "Solicitações de Janelas", "descricao": "Aprove janelas, sugira datas e dê ciência das paradas urgentes."},
            {"alvo": "Agenda Principal", "icone": "◰", "titulo": "Agenda Principal", "descricao": "Controle de janelas de box e manutenções programadas."},
            {"alvo": "Manual do Sistema", "icone": "🕮", "titulo": "Manual do Sistema", "descricao": "Consulte o guia operacional completo da plataforma."}
        ]

    st.markdown(
        f"""
        <div style='display: flex; align-items: center; justify-content: space-between; margin: 2px 0 2px 0;'>
            <span style='color: {TK["text"]}; font-weight: 700; font-size: 0.88rem;'>Acesso Rápido</span>
            <span style='color: {TK["muted"]}; font-size: 0.75rem;'>Hover de 2s para rolar continuamente ou clique no card</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    cards_json = json.dumps(cards_acesso, ensure_ascii=False)

    st.components.v1.html(
        f"""
        <style>
            * {{ box-sizing: border-box; font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif; }}
            body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
            .carousel-wrapper {{
                display: flex;
                align-items: center;
                gap: 8px;
                width: 100%;
                padding: 1px 0;
            }}
            .arrow-btn {{
                background-color: #3B2E25;
                border: 1.2px solid #C5A059;
                color: #FFFFFF;
                width: 32px;
                height: 60px;
                border-radius: 8px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.4rem;
                flex-shrink: 0;
                transition: all 0.2s ease;
                user-select: none;
                -webkit-tap-highlight-color: transparent;
            }}
            .arrow-btn:hover {{
                background-color: #C5A059;
                color: #231F20;
            }}
            .track-window {{
                overflow: hidden;
                flex-grow: 1;
                width: 100%;
            }}
            .track {{
                display: flex;
                gap: 10px;
                transition: transform 0.45s cubic-bezier(0.25, 1, 0.5, 1);
                will-change: transform;
            }}
            .card {{
                flex: 0 0 calc((100% - 20px) / 3);
                min-width: 0;
                background: {TK['surface']};
                border: 1.2px solid {TK['border']};
                border-radius: 12px;
                padding: 6px 10px;
                display: flex;
                align-items: center;
                gap: 8px;
                height: 60px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
                box-sizing: border-box;
                cursor: pointer;
                transition: all 0.2s ease;
                -webkit-tap-highlight-color: transparent;
            }}
            .card:hover {{
                border: 1.2px solid #C5A059;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(197, 160, 89, 0.18);
            }}
            .icon-box {{
                width: 34px;
                height: 34px;
                background: {TK['surface2']};
                border: 1px solid {TK['line']};
                border-radius: 8px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.2rem;
                color: {TK['text']};
                flex-shrink: 0;
            }}
            .card-texts {{
                display: flex;
                flex-direction: column;
                min-width: 0;
                justify-content: center;
            }}
            .card-title {{
                margin: 0;
                font-size: 0.84rem;
                font-weight: 700;
                color: {TK['text']};
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                line-height: 1.15;
            }}
            .card-sub {{
                margin: 1px 0 0 0;
                font-size: 0.70rem;
                color: {TK['muted']};
                line-height: 1.15;
                display: -webkit-box;
                -webkit-line-clamp: 2;
                -webkit-box-orient: vertical;
                overflow: hidden;
            }}
            
            /* Ajustes responsivos para telas de celular (evita cortes e travamentos de toque) */
            @media (max-width: 768px) {{
                .card {{
                    flex: 0 0 calc((100% - 10px) / 2);
                }}
                .card-title {{
                    font-size: 0.78rem;
                }}
                .card-sub {{
                    font-size: 0.65rem;
                }}
            }}
        </style>

        <div class="carousel-wrapper">
            <button class="arrow-btn" id="btnPrev">‹</button>
            <div class="track-window">
                <div class="track" id="track"></div>
            </div>
            <button class="arrow-btn" id="btnNext">›</button>
        </div>

        <script>
            const cardsData = {cards_json};
            const track = document.getElementById('track');
            const btnPrev = document.getElementById('btnPrev');
            const btnNext = document.getElementById('btnNext');
            
            // Ajusta o número de cartões visíveis dinamicamente dependendo da largura da tela
            let visibleCount = window.innerWidth <= 768 ? Math.min(2, cardsData.length) : 3;
            let currentIndex = 0;
            let intervalTimer = null;

            cardsData.forEach((c) => {{
                const el = document.createElement('div');
                el.className = 'card';
                el.innerHTML = `
                    <div class="icon-box">${{c.icone}}</div>
                    <div class="card-texts">
                        <p class="card-title">${{c.titulo}}</p>
                        <p class="card-sub">${{c.descricao}}</p>
                    </div>
                `;
                el.addEventListener('click', () => {{
                    try {{
                        const parentWindow = window.parent;
                        const sidebarBtns = Array.from(parentWindow.document.querySelectorAll('section[data-testid="stSidebar"] button'));
                        const targetBtn = sidebarBtns.find(b => b.innerText && b.innerText.includes(c.alvo));
                        if (targetBtn) {{
                            targetBtn.click();
                        }} else {{
                            const url = new URL(parentWindow.location.href);
                            url.searchParams.set('nav', c.alvo);
                            parentWindow.location.href = url.href;
                        }}
                    }} catch (e) {{
                        window.parent.location.search = '?nav=' + encodeURIComponent(c.alvo);
                    }}
                }});
                track.appendChild(el);
            }});

            const maxIndex = Math.max(0, cardsData.length - visibleCount);

            function updateTrack() {{
                const cardPercent = 100 / visibleCount;
                const gapPx = (currentIndex * 10) / visibleCount;
                track.style.transform = `translateX(calc(-${{currentIndex * cardPercent}}% - ${{gapPx}}px))`;
            }}

            function stepNext() {{
                if (currentIndex < maxIndex) {{
                    currentIndex++;
                }} else {{
                    currentIndex = 0;
                }}
                updateTrack();
            }}

            function stepPrev() {{
                if (currentIndex > 0) {{
                    currentIndex--;
                }} else {{
                    currentIndex = maxIndex;
                }}
                updateTrack();
            }}

            btnNext.addEventListener('click', stepNext);
            btnPrev.addEventListener('click', stepPrev);

            btnNext.addEventListener('mouseenter', () => {{
                clearInterval(intervalTimer);
                intervalTimer = setInterval(stepNext, 2000);
            }});
            btnNext.addEventListener('mouseleave', () => {{
                clearInterval(intervalTimer);
            }});

            btnPrev.addEventListener('mouseenter', () => {{
                clearInterval(intervalTimer);
                intervalTimer = setInterval(stepPrev, 2000);
            }});
            btnPrev.addEventListener('mouseleave', () => {{
                clearInterval(intervalTimer);
            }});
        </script>
        """,
        height=66
    )

    aba_ativa = st.session_state.opcao_selecionada
    
# Captura segura da aba ativa selecionada no menu
    aba_ativa = st.session_state.opcao_selecionada
    
    # Blindagem do Mr. Halley para nunca abrir sozinho ao trocar de aba
    if "mr_halley_aberto" not in st.session_state:
        st.session_state.mr_halley_aberto = False

    if "Dashboard" in aba_ativa:
        st.markdown("<h4 style='color: #2D241E; font-weight: 700; margin-bottom: 16px;'>Cronograma Geral de Manutenção</h4>", unsafe_allow_html=True)
        
        df_dash_stats = carregar_tarefas_empresa(emp_id)
        agendados_hoje, concluidos_total, pendentes_total = 0, 0, 0
        
        if not df_dash_stats.empty:
            df_dash_stats['data_dt'] = pd.to_datetime(df_dash_stats['data'], errors='coerce').dt.date
            hoje_dt = datetime.now().date()
            agendados_hoje = len(df_dash_stats[df_dash_stats['data_dt'] == hoje_dt])
            concluidos_total = len(df_dash_stats[df_dash_stats['realizado'] == True])
            pendentes_total = len(df_dash_stats[df_dash_stats['realizado'] == False])

        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-icon-box' style='background: #F4E8D1; color: #C5A059;'>📅</div>
                    <div style='text-align: right;'>
                        <span class='metric-label'>Agendados hoje</span>
                        <div class='metric-value'>{agendados_hoje}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with col_m2:
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-icon-box metric-icon-dark'>✓</div>
                    <div style='text-align: right;'>
                        <span class='metric-label'>Concluídos</span>
                        <div class='metric-value'>{concluidos_total}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with col_m3:
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-icon-box' style='background: #FAECE4; color: #E65100;'>🕒</div>
                    <div style='text-align: right;'>
                        <span class='metric-label'>Pendentes</span>
                        <div class='metric-value'>{pendentes_total}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # --- PAINEL DE MONITORAMENTO DE VENCIMENTOS DE PLANOS NO DASHBOARD ---
        st.divider()
        st.markdown("<h4 style='color: #2D241E; font-weight: 700; margin-bottom: 12px;'>⏳ Controle de Vencimentos de Planos por Veículo</h4>", unsafe_allow_html=True)
        st.caption("Acompanhamento preditivo e preventivo do saldo restante, exibindo a próxima meta de preventiva. Ordenado por urgência.")

        try:
            df_planos_dash = carregar_planos_master_empresa(emp_id)
            if not df_planos_dash.empty:
                lista_status_frota = []
                avisos_pendencia_medidor = set()
                df_medidores_all = carregar_medidores_empresa(emp_id)
                df_tarefas_all = carregar_tarefas_empresa(emp_id)
                
                for _, p in df_planos_dash.iterrows():
                    prefs = [x.strip() for x in str(p['prefixo']).split(",") if x.strip()]
                    crit = p['tipo_criterio']
                    intervalo_limite = float(p['intervalo_valor'])
                    
                    for pref in prefs:
                        med_veiculo = df_medidores_all[df_medidores_all['prefixo'].astype(str).str.lower() == str(pref).lower()]
                        med_hor_reg, med_odo_reg, data_med_reg = 0.0, 0.0, "-"
                        if not med_veiculo.empty:
                            primeira_med = med_veiculo.iloc[0]
                            med_hor_reg = float(primeira_med.get('horimetro') or 0.0)
                            med_odo_reg = float(primeira_med.get('odometro') or 0.0)
                            data_med_reg = str(primeira_med.get('data_leitura') or "-")

                        # Busca tarefas atreladas especificamente a este veículo E a este plano
                        tarefas_veiculo = df_tarefas_all[
                            (df_tarefas_all['prefixo'].astype(str).str.lower() == str(pref).lower()) & 
                            (df_tarefas_all['descricao'].astype(str).str.contains(str(p['nome_plano']), case=False, na=False))
                        ] if not df_tarefas_all.empty else pd.DataFrame()
                        
                        os_hor_reg, os_odo_reg, data_os_reg, numero_os_recente = 0.0, 0.0, "-", "-"
                        
                        if not tarefas_veiculo.empty:
                            pendente_veiculo = tarefas_veiculo[tarefas_veiculo['realizado'] == False]
                            if not pendente_veiculo.empty:
                                numero_os_recente = str(pendente_veiculo.iloc[0].get('numero_os') or "").replace('.0', '')
                            else:
                                primeira_tarefa = tarefas_veiculo[tarefas_veiculo['realizado'] == True]
                                if not primeira_tarefa.empty:
                                    numero_os_recente = str(primeira_tarefa.iloc[0].get('numero_os') or "").replace('.0', '')
                                    data_os_reg = str(primeira_tarefa.iloc[0].get('data') or "-")
                                    desc_os = str(primeira_tarefa.iloc[0].get('descricao') or "")
                                    try:
                                        if "Horímetro:" in desc_os: os_hor_reg = float(desc_os.split("Horímetro:")[1].split("h")[0].strip())
                                        if "Odômetro:" in desc_os: os_odo_reg = float(desc_os.split("Odômetro:")[1].split("km")[0].strip())
                                    except Exception: pass

                        tem_leitura_sistema = True if crit == "Dias" or med_hor_reg > 0 or os_hor_reg > 0 or med_odo_reg > 0 or os_odo_reg > 0 else False
                        if not tem_leitura_sistema and crit in ["Horímetro", "Odômetro"]: avisos_pendencia_medidor.add(pref)

                        if crit == "Horímetro":
                            if med_hor_reg >= os_hor_reg:
                                ultima_leitura_geral, data_leitura_geral = med_hor_reg, data_med_reg
                            else:
                                ultima_leitura_geral, data_leitura_geral = os_hor_reg, data_os_reg
                        elif crit == "Odômetro":
                            if med_odo_reg >= os_odo_reg:
                                ultima_leitura_geral, data_leitura_geral = med_odo_reg, data_med_reg
                            else:
                                ultima_leitura_geral, data_leitura_geral = os_odo_reg, data_os_reg
                        else:
                            ultima_leitura_geral = 0.0
                            data_leitura_geral = data_med_reg if data_med_reg != "-" else data_os_reg

                        ultima_preventiva_val = os_hor_reg if crit == "Horímetro" else (os_odo_reg if crit == "Odômetro" else 0.0)

                        atual_val = ultima_leitura_geral
                        if crit in ["Horímetro", "Odômetro"]:
                            if not tem_leitura_sistema:
                                saldo_restante, proxima_preventiva_val = 0.0, 0.0
                            elif ultima_preventiva_val > 0 and atual_val >= ultima_preventiva_val:
                                rodado_desde_ultima = atual_val - ultima_preventiva_val
                                saldo_restante = intervalo_limite - (rodado_desde_ultima % intervalo_limite)
                                if saldo_restante <= 0: saldo_restante = intervalo_limite
                                blocos = int(rodado_desde_ultima // intervalo_limite) + 1
                                proxima_preventiva_val = ultima_preventiva_val + (blocos * intervalo_limite)
                            else:
                                saldo_restante = intervalo_limite - (atual_val % intervalo_limite)
                                if saldo_restante == 0: saldo_restante = intervalo_limite
                                proxima_preventiva_val = atual_val + saldo_restante
                        else:
                            saldo_restante, proxima_preventiva_val = intervalo_limite, 0.0
                        
                        lista_status_frota.append({
                            "Plano": p['nome_plano'], "Tipo": p['tipo_os'], "Nº OS": numero_os_recente if numero_os_recente != "" else "-",
                            "Veículo": pref, "Critério": crit, "Intervalo Padrão": int(intervalo_limite),
                            "Última Leitura": f"{ultima_leitura_geral:,.1f}".replace(",", ".") if (crit != "Dias" and ultima_leitura_geral > 0) else ("-" if crit == "Dias" else "⚠️ Sem Leitura"),
                            "Data Ref.": data_leitura_geral if (crit == "Dias" or ultima_leitura_geral > 0) else "-",
                            "Última Preventiva (Leitura)": f"{ultima_preventiva_val:,.1f}".replace(",", ".") if (crit != "Dias" and ultima_preventiva_val > 0) else "-",
                            "Data da Preventiva": data_os_reg if (crit == "Dias" or ultima_preventiva_val > 0) else "-",
                            "Próxima Preventiva": f"{proxima_preventiva_val:,.1f} {'km' if crit=='Odômetro' else 'h'}".replace(",", ".") if (crit != "Dias" and proxima_preventiva_val > 0) else "-",
                            "_saldo_ordem": saldo_restante,
                            "Saldo Restante Estimado": f"{saldo_restante:,.1f} {'km' if crit=='Odômetro' else 'h' if crit=='Horímetro' else 'dias'}".replace(",", ".") if (crit == "Dias" or tem_leitura_sistema) else "Aguardando Leitura"
                        })

                if avisos_pendencia_medidor:
                    veiculos_str = ", ".join(sorted(avisos_pendencia_medidor))
                    st.warning(f"💡 **Orientação de Medidor:** O(s) veículo(s) **{veiculos_str}** não possuem valores de horímetro/odômetro registrados.")

                df_status_final = pd.DataFrame(lista_status_frota)
                if not df_status_final.empty:
                    df_status_final = df_status_final.sort_values(by="_saldo_ordem", ascending=True).drop(columns=["_saldo_ordem"])
                    st.session_state.df_vencimentos_cache = df_status_final

                    st.data_editor(
                        df_status_final,
                        column_config={
                            "Plano": st.column_config.TextColumn("Plano", width="medium"),
                            "Tipo": st.column_config.TextColumn("Tipo", width="small"),
                            "Nº OS": st.column_config.TextColumn("Nº OS", width="small"),
                            "Veículo": st.column_config.TextColumn("Veículo", width="small"),
                            "Critério": st.column_config.TextColumn("Critério", width="small"),
                            "Intervalo Padrão": st.column_config.NumberColumn("Intervalo\nPadrão", width="small"),
                            "Última Leitura": st.column_config.TextColumn("Última\nLeitura", width="small"),
                            "Data Ref.": st.column_config.TextColumn("Data\nRef.", width="small"),
                            "Última Preventiva (Leitura)": st.column_config.TextColumn("Última\nPreventiva\n(Leitura)", width="medium"),
                            "Data da Preventiva": st.column_config.TextColumn("Data\nPreventiva", width="small"),
                            "Próxima Preventiva": st.column_config.TextColumn("Próxima\nPreventiva", width="medium"),
                            "Saldo Restante Estimado": st.column_config.TextColumn("Saldo\nRestante", width="medium")
                        },
                        hide_index=True, use_container_width=True, disabled=True, key="tabela_dashboard_compacta"
                    )
                else:
                    st.info("Nenhum veículo vinculado aos planos cadastrados.")
            else:
                st.info("Nenhum plano master cadastrado para monitoramento.")
        except Exception as e:
            st.error(f"Erro ao carregar o painel preditivo: {e}")

    elif "Gestão Master" in aba_ativa and usuario_ativo == "bruno":
        st.subheader("👑 Painel de Controle Master")
        
        llm = obter_llm()
        if llm:
            if st.button("✨ Sugerir Manutenção com IA"):
                try:
                    resp = llm.invoke("O motorista relatou barulho na suspensão do veículo X. O que pode ser em poucas palavras?")
                    st.write(resp.content)
                except Exception:
                    st.error("Erro na comunicação com a IA.")
        
        st.info("💡 Bruno, aqui você ativa os pagamentos e define os prazos das empresas.")
        df_empresas = pd.read_sql(text("SELECT id, nome, email, data_cadastro, data_expiracao, status_assinatura FROM empresa ORDER BY id DESC"), engine)
        if not df_empresas.empty:
            for _, row in df_empresas.iterrows():
                with st.container(border=True):
                    c1, c2, c3, c4 = st.columns([2, 2, 1.5, 1])
                    c1.write(f"**Empresa:** {row['nome']}\n\n**Email:** {row['email']}")
                    c2.write(f"📅 Cadastro: {row['data_cadastro']}\n\n⌛ Expira: {row['data_expiracao']}")
                    status_cor = "green" if row['status_assinatura'] == 'ativo' else "orange"
                    c3.markdown(f"Status: :{status_cor}[{row['status_assinatura'].upper()}]")
                    if row['status_assinatura'] != 'ativo':
                        if c4.button("✅ Ativar", key=f"ativar_{row['id']}", use_container_width=True):
                            with engine.connect() as conn:
                                conn.execute(text("UPDATE empresa SET status_assinatura = 'ativo', data_expiracao = :d WHERE id = :i"), {"d": datetime.now().date() + timedelta(days=365), "i": row['id']})
                                conn.commit()
                            st.rerun()
                    else:
                        if c4.button("🚫 Bloquear", key=f"bloq_{row['id']}", use_container_width=True):
                            with engine.connect() as conn:
                                conn.execute(text("UPDATE empresa SET status_assinatura = 'ativo', data_expiracao = :d WHERE id = :i"), 
                                             {"d": datetime.now().date() + timedelta(days=30), "i": row['id']})
                                conn.commit()
                            st.rerun()

    elif "Abrir Solicitação" in aba_ativa:
        st.subheader("✍️ Nova Solicitação de Manutenção")
        st.info("💡 **Dica:** O sistema salvará automaticamente sua solicitação caso esteja sem internet.")
        
        emp_id = st.session_state.get("empresa", "U2T_MATRIZ")
        nome_motorista = st.session_state.get("usuario_ativo", "Motorista")
        hoje_str = datetime.now().strftime("%Y-%m-%d")

        # Exibe o aviso de sucesso armazenado na sessão
        if st.session_state.get("sucesso_solicitacao"):
            st.success(st.session_state.sucesso_solicitacao)
            del st.session_state.sucesso_solicitacao

        # Formulário Oculto Exclusivo da Aba (A ponte local)
        with st.form("form_sync_oculto_aba", clear_on_submit=True):
            p_sync = st.text_input("p_sync", key="p_sync_aba", label_visibility="collapsed")
            d_sync = st.text_input("d_sync", key="d_sync_aba", label_visibility="collapsed")
            btn_sync = st.form_submit_button("SyncSolicitacaoMotorista", use_container_width=True)
            
            if btn_sync and p_sync and d_sync:
                with engine.connect() as conn:
                    conn.execute(text("""
                        INSERT INTO chamados (motorista, prefixo, descricao, data_solicitacao, status, empresa_id) 
                        VALUES (:m, :p, :d, :dt, 'Pendente', :eid)
                    """), {
                        "m": nome_motorista, "p": p_sync, "d": d_sync, 
                        "dt": str(datetime.now().date()), "eid": str(emp_id)
                    })
                    conn.commit()
                st.session_state.sucesso_solicitacao = "✅ Solicitação enviada com sucesso!"
                st.rerun()

        st.components.v1.html(f"""
            <div style="display:none;">{time_module.time()}</div>
            <style>
                body {{ font-family: 'Segoe UI', sans-serif; padding: 5px; margin: 0; color: {TK['text']}; color-scheme: {TK['scheme']}; }}
                label {{ font-size: 13px; font-weight: 600; margin-bottom: 4px; display: block; color: {TK['text']}; }}
                input, textarea {{ width: 100%; padding: 6px 10px; margin-bottom: 12px; border: 1px solid {TK['border']}; border-radius: 6px; box-sizing: border-box; font-size: 14px; background: {TK['input_bg']}; color: {TK['input_text']}; }}
                input:focus, textarea:focus {{ border-color: {TK['accent']}; outline: none; box-shadow: 0 0 0 1px {TK['accent']}; }}
                .btn-container {{ text-align: right; margin-top: 5px; }}
                button {{ padding: 8px 16px; background: {TK['btn_bg']}; color: {TK['btn_text']}; font-weight: bold; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; transition: 0.2s; width: auto; min-width: 180px; display: inline-block; }}
                button:hover {{ background: {TK['btn_hover']}; }}
                #msg-feedback {{ margin-top: 10px; padding: 10px; border-radius: 6px; display: none; text-align: center; font-size: 14px; font-weight: bold; }}
            </style>
            <div id="form-container">
                <label>Prefixo do Veículo</label>
                <input type="text" id="offline_prefixo" placeholder="Ex: 44001" aria-label="p_sync">
                
                <label>Descrição do Problema</label>
                <textarea id="offline_descricao" rows="4" aria-label="d_sync" placeholder="Descreva o problema..."></textarea>
                
                <div class="btn-container">
                    <button onclick="enviar()">Enviar Solicitação</button>
                </div>
                <div id="msg-feedback"></div>
            </div>
            <script>
                function enviar() {{
                    const pref = document.getElementById('offline_prefixo').value.trim();
                    const desc = document.getElementById('offline_descricao').value.trim();
                    const feedback = document.getElementById('msg-feedback');
                    
                    if(!pref || !desc) {{
                        feedback.style.display = 'block'; 
                        feedback.style.background = '#FFCDD2'; 
                        feedback.style.color = '#B71C1C'; 
                        feedback.innerText = "⚠️ Preencha os campos obrigatórios."; 
                        return;
                    }}

                    if(navigator.onLine) {{
                        const doc = window.parent.document;
                        const inputPref = doc.querySelector('input[aria-label="p_sync"]');
                        const inputDesc = doc.querySelector('input[aria-label="d_sync"]');
                        
                        if (inputPref && inputDesc) {{
                            const btn = inputPref.closest('div[data-testid="stForm"]')?.querySelector('button');
                            if (btn) {{
                                let setVal = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                                setVal.call(inputPref, pref); 
                                inputPref.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                
                                setVal.call(inputDesc, desc); 
                                inputDesc.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                
                                feedback.style.display = 'block'; 
                                feedback.style.background = '#C8E6C9'; 
                                feedback.style.color = '#2E7D32'; 
                                feedback.innerText = "Enviando para a oficina...";
                                
                                setTimeout(() => {{ btn.click(); }}, 100);
                            }}
                        }}
                    }} else {{
                        const req = indexedDB.open("Up2Today_OfflineDB", 1);
                        req.onsuccess = function(e) {{
                            const db = e.target.result;
                            const tx = db.transaction(["fila_offline"], "readwrite");
                            tx.objectStore("fila_offline").add({{ 
                                tipo: "chamado_motorista", 
                                prefixo: pref, 
                                descricao: desc, 
                                motorista: "{nome_motorista}", 
                                data: "{hoje_str}" 
                            }});
                            feedback.style.display = 'block'; 
                            feedback.style.background = '#C8E6C9'; 
                            feedback.style.color = '#2E7D32'; 
                            feedback.innerText = "📶 Salvo Offline! O chamado será enviado quando a internet voltar.";
                            
                            document.getElementById('offline_prefixo').value = ''; 
                            document.getElementById('offline_descricao').value = '';
                        }};
                    }}
                }}
            </script>
        """, height=280)

        # Oculta o formulário Python que serve apenas de ponte
        st.markdown("""
            <style>
                div[data-testid="stForm"]:has(input[aria-label="p_sync"]) { display: none !important; }
            </style>
        """, unsafe_allow_html=True)

    elif "Status" in aba_ativa:
        st.subheader("📜 Status dos Meus Veículos")
        st.info("Aqui você pode ver se o seu veículo já foi agendado ou concluído pela oficina.")
        df_status = pd.read_sql(text("SELECT prefixo, data_solicitacao as data, status, descricao FROM chamados WHERE empresa_id = :eid ORDER BY id DESC"), engine, params={"eid": str(emp_id)})
        st.dataframe(df_status, use_container_width=True, hide_index=True)
    
    elif "Manual do Sistema" in aba_ativa:
        st.subheader("📖 Manual Oficial e Treinamento")
        with st.container(border=True):
            st.markdown(f"### 📥 Documentação Oficial {NOME_SISTEMA}")
            try:
                pdf_manual_content = gerar_pdf_manual_oficial_pro()
                st.download_button(
                    label="📥 BAIXAR MANUAL PREMIUM (PDF)",
                    data=pdf_manual_content,
                    file_name="Manual_Up2Today_Pro.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary"
                )
            except Exception:
                st.error("Erro ao gerar o arquivo PDF. Verifique a codificação dos textos.")

        st.divider()
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            with st.expander("👑 Perfil ADMINISTRADOR", expanded=True):
                st.write("- Gestão total da Agenda.\n- Cadastro de usuários.\n- Análise de indicadores.")
        with col_m2:
            with st.expander("🚛 Perfil MOTORISTA", expanded=True):
                st.write("- Interface para celular.\n- Abertura de chamados.\n- Acompanhamento de status.")
        st.info("💡 Este manual explica a diferença entre os níveis de acesso e como maximizar os lucros da oficina.")

    elif "OSs Pendentes" in aba_ativa:
        if 'os_em_baixa' not in st.session_state:
            st.session_state.os_em_baixa = None

        if st.session_state.os_em_baixa is not None:
            os_data = st.session_state.os_em_baixa
            os_num = str(os_data['numero_os']).split('.')[0]
            tipo_os_atual = os_data.get('tipo_os', 'Corretiva')
            
            st.button("⬅️ Voltar para a Lista", on_click=lambda: setattr(st.session_state, 'os_em_baixa', None))
            st.subheader(f"⚡ Baixa Técnica [{tipo_os_atual}]: OS {os_num}")
            
            with st.container(border=True):
                st.write(f"🚜 **Veículo:** {os_data['prefixo']}")
                st.write(f"📝 **Serviço Planejado:** {os_data['descricao']}")
                
                # Formulário Oculto de Ponte (Para comunicação Online)
                with st.form("form_sync_baixa_oculta", clear_on_submit=True):
                    payload_baixa = st.text_input("payload_baixa", key="payload_baixa_aba", label_visibility="collapsed")
                    btn_sync_baixa = st.form_submit_button("SyncBaixaTecnica", use_container_width=True)

                    if btn_sync_baixa and payload_baixa:
                        import json
                        try:
                            p_baixa = json.loads(payload_baixa)
                            h_b = float(p_baixa.get("horimetro") or 0.0)
                            o_b = float(p_baixa.get("odometro") or 0.0)
                            resp_extras = ""
                            if p_baixa.get("val_medido"): resp_extras += f" | [Valor Medido: {p_baixa.get('val_medido')}]"
                            if p_baixa.get("status_check"): resp_extras += f" | [Status: {p_baixa.get('status_check')}]"
                            
                            with engine.connect() as conn:
                                if h_b == 0.0 and o_b == 0.0:
                                    m_fall = conn.execute(
                                        text("""
                                            SELECT horimetro, odometro 
                                            FROM medidores_frota 
                                            WHERE empresa_id = :eid AND prefixo = :p 
                                            ORDER BY ABS(data_leitura - CAST(:dt AS DATE)) ASC LIMIT 1
                                        """), 
                                        {"eid": str(emp_id), "p": p_baixa.get("prefixo"), "dt": p_baixa.get("data_baixa")}
                                    ).fetchone()
                                    if m_fall: 
                                        h_b, o_b = float(m_fall[0] or 0), float(m_fall[1] or 0)
                                    
                                relato_final = f"Execução: {p_baixa.get('relato_base')}{resp_extras}; Mecânico: {p_baixa.get('exec_baixa')}; Horário: {p_baixa.get('ini_baixa')}-{p_baixa.get('fim_baixa')} | [Baixa - Horímetro: {h_b}h, Odômetro: {o_b}km]"
                                
                                conn.execute(text("""
                                    UPDATE tarefas 
                                    SET realizado = True, 
                                        data = :dt_baixa, 
                                        descricao = 'OS: ' || :os || '; Prefixo: ' || :pref || '; ' || COALESCE(descricao, '') || '; ' || :relato 
                                    WHERE id = :id_banco AND empresa_id = :eid
                                """), {"dt_baixa": p_baixa.get("data_baixa"), "relato": relato_final, "os": os_num, "pref": p_baixa.get("prefixo"), "id_banco": int(p_baixa.get("id_tarefa")), "eid": str(emp_id)})
                                conn.commit()
                                
                            st.session_state.pending_success = f"✅ OS {os_num} finalizada e salva com sucesso!"
                            st.session_state.os_em_baixa = None
                            st.cache_data.clear()
                            st.rerun()
                        except Exception:
                            pass

                # Criação dos campos extras dinâmicos
                extra_html = ""
                if tipo_os_atual == "Preditiva":
                    extra_html = """<div><label>🔍 Valor Medido</label><input type="number" step="0.1" id="off_val_medido"></div>"""
                elif tipo_os_atual == "Checklist":
                    extra_html = """<div><label>✔️ Avaliação de Checklist</label><select id="off_status_check"><option value="Conforme (C)">Conforme (C)</option><option value="Não conforme (NC)">Não conforme (NC)</option></select></div>"""

                hoje_str = datetime.now().strftime("%Y-%m-%d")
                
                # Formulário Híbrido Blindado (Offline + Compacto)
                st.components.v1.html(f"""
                    <style>
                        body {{ font-family: 'Segoe UI', sans-serif; color: {TK['text']}; color-scheme: {TK['scheme']}; padding: 5px; margin: 0; background: transparent; }}
                        label {{ font-size: 13px; font-weight: 600; margin-bottom: 4px; display: block; color: {TK['text']}; }}
                        input, select, textarea {{ width: 100%; padding: 8px; margin-bottom: 12px; border: 1px solid {TK['border']}; border-radius: 6px; box-sizing: border-box; background: {TK['input_bg']}; color: {TK['input_text']}; font-size: 14px; }}
                        input:focus, select:focus, textarea:focus {{ border-color: {TK['accent']}; outline: none; box-shadow: 0 0 0 1px {TK['accent']}; }}
                        .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }}
                        .btn-wrapper {{ text-align: right; margin-top: 5px; }}
                        button {{ width: auto; min-width: 200px; padding: 12px 24px; background: {TK['btn_bg']}; color: {TK['btn_text']}; font-weight: bold; border: none; border-radius: 6px; cursor: pointer; transition: 0.2s; font-size: 15px; display: inline-block; }}
                        button:hover {{ background: {TK['btn_hover']}; }}
                        #msg-feedback {{ margin-top: 10px; padding: 10px; border-radius: 6px; display: none; text-align: center; font-size: 14px; font-weight: bold; }}
                    </style>
                    <div id="form-container">
                        <div class="grid-3">
                            <div><label>Data de Realização</label><input type="date" id="off_data_baixa" value="{hoje_str}"></div>
                            <div><label>Horímetro Atual (Opc.)</label><input type="number" step="1" id="off_hor"></div>
                            <div><label>Odômetro Atual (Opc.)</label><input type="number" step="1" id="off_odo"></div>
                        </div>
                        <div class="grid-3">
                            <div><label>Mecânico Responsável</label><input type="text" id="off_exec_baixa"></div>
                            <div><label>Início</label><input type="time" id="off_ini_baixa" value="08:00"></div>
                            <div><label>Fim</label><input type="time" id="off_fim_baixa" value="10:00"></div>
                        </div>
                        {extra_html}
                        <label>O que foi feito de fato / Observações gerais?</label>
                        <textarea id="off_relato" rows="3"></textarea>
                        
                        <div class="btn-wrapper">
                            <button onclick="enviarBaixa()">💾 Finalizar Baixa Técnica</button>
                        </div>
                        <div id="msg-feedback"></div>
                    </div>
                    <script>
                        function enviarBaixa() {{
                            const payload = {{
                                id_tarefa: "{os_data['id']}",
                                numero_os: "{os_num}",
                                prefixo: "{os_data['prefixo']}",
                                data_baixa: document.getElementById('off_data_baixa').value,
                                horimetro: document.getElementById('off_hor').value,
                                odometro: document.getElementById('off_odo').value,
                                exec_baixa: document.getElementById('off_exec_baixa').value.trim(),
                                ini_baixa: document.getElementById('off_ini_baixa').value,
                                fim_baixa: document.getElementById('off_fim_baixa').value,
                                relato_base: document.getElementById('off_relato').value.trim(),
                                val_medido: document.getElementById('off_val_medido') ? document.getElementById('off_val_medido').value : '',
                                status_check: document.getElementById('off_status_check') ? document.getElementById('off_status_check').value : ''
                            }};
                            
                            const feedback = document.getElementById('msg-feedback');
                            if(!payload.relato_base) {{
                                feedback.style.display = 'block'; feedback.style.background = '#FFCDD2'; feedback.style.color = '#B71C1C'; feedback.innerText = "⚠️ A descrição do serviço é obrigatória."; return;
                            }}

                            if(navigator.onLine) {{
                                const doc = window.parent.document;
                                const allForms = Array.from(doc.querySelectorAll('div[data-testid="stForm"]'));
                                const abaForm = allForms.find(f => f.textContent.includes('SyncBaixaTecnica'));
                                
                                if (abaForm) {{
                                    const input = abaForm.querySelector('input[type="text"]');
                                    const btn = abaForm.querySelector('button');
                                    if (input && btn) {{
                                        let setVal = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                                        setVal.call(input, JSON.stringify(payload)); input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                        btn.click();
                                    }}
                                }}
                            }} else {{
                                const req = indexedDB.open("Up2Today_OfflineDB", 1);
                                req.onsuccess = function(e) {{
                                    const db = e.target.result;
                                    db.transaction(["fila_offline"], "readwrite").objectStore("fila_offline").add({{ tipo: "baixa_tecnica", ...payload }});
                                    feedback.style.display = 'block'; feedback.style.background = '#C8E6C9'; feedback.style.color = '#2E7D32'; feedback.innerText = "📶 Baixa Salva Offline!";
                                    setTimeout(() => {{ document.getElementById('off_relato').value = ''; }}, 1000);
                                }};
                            }}
                        }}
                    </script>
                """, height=350)

        else:
            st.subheader("⏳ Ordens de Serviço em Aberto")
            try:
                query = text("SELECT * FROM tarefas WHERE realizado = False AND empresa_id = :eid ORDER BY id DESC")
                df_p = pd.read_sql(query, engine, params={"eid": str(emp_id)})

                if not df_p.empty:
                    df_p['Nº OS'] = df_p['numero_os'].astype(str).str.replace('.0', '', regex=False)
                    st.info("Clique em uma linha para abrir a tela de baixa.")
                    
                    event = st.dataframe(
                        df_p[['Nº OS', 'prefixo', 'descricao', 'id']], 
                        column_config={"id": None, "Nº OS": st.column_config.TextColumn("Nº OS", width="small")},
                        hide_index=True, use_container_width=True,
                        on_select="rerun", selection_mode="single-row"
                    )

                    if event.selection.rows:
                        st.session_state.os_em_baixa = df_p.iloc[event.selection.rows[0]]
                        st.rerun()
                else:
                    st.info("Nenhuma OS pendente.")
            except Exception as e:
                st.error("Erro ao carregar lista."); st.code(str(e))
    
    elif "OSs Concluídas" in aba_ativa:
        st.subheader("✅ Histórico de OSs Concluídas")
        if st.button("🔄 Atualizar Relatório"):
            st.cache_data.clear()
            st.rerun()

        try:
            query_c = text("""
                SELECT 
                    id,
                    REPLACE(CAST(numero_os AS TEXT), '.0', '') as os_formatada,
                    data,
                    prefixo,
                    descricao 
                FROM tarefas 
                WHERE realizado = True 
                AND empresa_id = :eid
                ORDER BY id DESC
            """)
            with engine.connect() as conn:
                df_c = pd.read_sql(query_c, conn, params={"eid": str(emp_id)})
            
            if not df_c.empty:
                df_c['os_formatada'] = df_c['os_formatada'].replace(['None', '', 'nan'], 'S/N')
                df_view = df_c[['os_formatada', 'data', 'prefixo', 'descricao']].copy()
                df_view.columns = ['Nº OS', 'Data', 'Veículo', 'Prontuário de Manutenção']
                
                st.write(f"### 📋 {len(df_view)} Manutenções Registradas")
                st.dataframe(df_view, use_container_width=True)
                csv = df_view.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Baixar Relatório", csv, "historico_up2today.csv", "text/csv")
            else:
                st.info("Nenhuma OS concluída encontrada.")
        except Exception as e:
            st.error("Erro ao carregar histórico."); st.code(str(e))
            
    elif "Agenda Principal" in aba_ativa:
        st.subheader("📅 Cronograma Geral de Manutenções")
        
        try:
            df_stats = pd.read_sql(text("SELECT data, realizado FROM tarefas WHERE empresa_id = :eid"), engine, params={"eid": str(emp_id)})
            if not df_stats.empty:
                df_stats['data'] = pd.to_datetime(df_stats['data']).dt.date
                hoje_dt = datetime.now().date()
                df_hoje = df_stats[df_stats['data'] == hoje_dt]
                
                m1, m2, m3 = st.columns(3)
                with m1: st.metric("Agendados Hoje", len(df_hoje))
                with m2: st.metric("Concluídos", len(df_hoje[df_hoje['realizado'] == True]))
                with m3: st.metric("Pendentes", len(df_hoje[df_hoje['realizado'] == False]))
                st.divider()
        except Exception:
            st.info("ℹ️ Nenhuma métrica para exibir ou banco inicializando. A agenda está pronta para uso abaixo.")
            st.divider()

        with st.popover("💡 Como usar a Agenda?"):
            st.markdown("""
                ### 📅 Guia Rápido - Agenda Principal
                1. Selecione a OS na lista.
                2. Grave o áudio citando seu Nome, Prefixo e Horários.
                3. Confira a transcrição e clique em Confirmar.
                4. **Regra dos Horários:** Digite apenas os números (ex: 800, Salva como 08:00).
            """)

        if "exibir_bot" not in st.session_state:
            st.session_state.exibir_bot = True

        st.markdown("""
            <style>
                div[data-testid="stPopoverBody"] { width: 850px !important; max-width: 90vw !important; }
                .pulsing-dot {
                    height: 10px; width: 10px; background-color: #ff4b4b;
                    border-radius: 50%; display: inline-block; margin-right: 5px;
                    box-shadow: 0 0 0 0 rgba(255, 75, 75, 1); animation: pulse 1.5s infinite;
                }
                @keyframes pulse {
                    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.8); }
                    70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(255, 75, 75, 0); }
                    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(255, 75, 75, 0); }
                }
            </style>
        """, unsafe_allow_html=True)

        df_atrasadas = pd.read_sql(text("SELECT * FROM tarefas WHERE data < :hoje AND realizado = False AND empresa_id = :eid"), 
                                   engine, params={"hoje": str(datetime.now().date()), "eid": str(emp_id)})

        if not df_atrasadas.empty:
            if st.session_state.exibir_bot:
                with st.container(border=True):
                    c_txt, c_solve, c_close = st.columns([0.65, 0.25, 0.1])
                    
                    with c_txt:
                        st.markdown(f"""<span class="pulsing-dot"></span> <b style='color: #ff4b4b;'>🔔 ATENÇÃO:</b> Você possui <b>{len(df_atrasadas)}</b> pendências atrasadas.""", unsafe_allow_html=True)
                    
                    with c_solve:
                        with st.popover("⚙️ Resolver", use_container_width=True):
                            st.markdown("### 🛠️ Gestão de Atrasos")
                            
                            container_botao_topo = st.container()

                            c1, c2 = st.columns(2)
                            if c1.button("✅ Concluir Tudo", use_container_width=True, key="mini_all"):
                                with engine.connect() as conn:
                                    conn.execute(text("UPDATE tarefas SET realizado=True WHERE data < :hoje AND realizado=False AND empresa_id=:eid"), {"hoje":str(datetime.now().date()), "eid":str(emp_id)})
                                    conn.commit()
                                st.cache_data.clear()
                                st.rerun()

                            if c2.button("📅 Trazer p/ Hoje", use_container_width=True, key="mini_today"):
                                with engine.connect() as conn:
                                    conn.execute(text("UPDATE tarefas SET data=:hoje WHERE data < :hoje AND realizado=False AND empresa_id=:eid"), {"hoje":str(datetime.now().date()), "eid":str(emp_id)})
                                    conn.commit()
                                st.cache_data.clear()
                                st.rerun()
                            
                            st.divider()
                            st.markdown("🔍 **Ajuste Pontual ou Baixa Rápida:**")
                            
                            df_atrasadas['Nº OS'] = df_atrasadas['numero_os'].astype(str).str.replace('.0', '', regex=False)
                            
                            event_atraso = st.dataframe(
                                df_atrasadas[['Nº OS', 'data', 'prefixo', 'descricao', 'id']],
                                column_config={
                                    "id": None, 
                                    "Nº OS": st.column_config.TextColumn("Nº OS", width="small"),
                                    "data": st.column_config.DateColumn("Data Original"),
                                    "prefixo": "Veículo", 
                                    "descricao": "Serviço"
                                },
                                hide_index=True, use_container_width=True,
                                on_select="rerun", selection_mode="single-row",
                                key="tabela_atrasos_popover"
                            )

                            if event_atraso.selection.rows:
                                idx_atraso = event_atraso.selection.rows[0]
                                os_data_atraso = df_atrasadas.iloc[idx_atraso]
                                os_label = str(os_data_atraso['Nº OS']) if str(os_data_atraso['Nº OS']) != 'nan' else "Sem Nº"
                                
                                with container_botao_topo:
                                    st.warning(f"OS Selecionada: **{os_label}**")
                                    if st.button(f"🚀 Abrir Baixa Técnica da OS {os_label}", type="primary", use_container_width=True, key="btn_baixa_topo"):
                                        st.session_state.os_em_baixa = os_data_atraso
                                        set_nav("OSs Pendentes")
                                        st.rerun()
                                    st.divider()

                    with c_close:
                        if st.button("❌", key="close_assist"):
                            st.session_state.exibir_bot = False
                            st.rerun()
        else:
            if st.button("🔔 Ver Pendências"):
                st.session_state.exibir_bot = True
                st.rerun()

        st.divider()
        
        # Caixa única unificada em azul destacada
        st.info("✍️ **Logística:** Preencha **Início** ou **Fim**. **PCM:** Defina **Área** ou **Executor**.")
        
        df_a = carregar_tarefas_empresa(emp_id)
        hoje_input, amanha = datetime.now().date(), datetime.now().date() + timedelta(days=1)
        
        c_per, c_area, c_turno = st.columns([0.4, 0.3, 0.3])
        st.session_state.setdefault("dt_filter", [hoje_input, amanha])
        with c_per: p_sel = st.date_input("Filtrar Período", key="dt_filter")
        
        opcoes_area = ["Todas"] + ORDEM_AREAS
        opcoes_turno = ["Todos"] + LISTA_TURNOS
        
        if st.session_state.get("filtro_agenda_area") not in opcoes_area:
            st.session_state["filtro_agenda_area"] = "Todas"
        if st.session_state.get("filtro_agenda_turno") not in opcoes_turno:
            st.session_state["filtro_agenda_turno"] = "Todos"
        with c_area: f_area = st.selectbox("Filtrar Área", opcoes_area, key="filtro_agenda_area")
        with c_turno: f_turno = st.selectbox("Filtrar Turno", opcoes_turno, key="filtro_agenda_turno")
        
        c_pdf, c_xls, _ = st.columns([0.2, 0.2, 0.6])

        def formatar_hora_simples(val):
            if not val or str(val).strip() in ["None", "nan", ""]:
                return "00:00"
            v = ''.join(filter(str.isdigit, str(val)))
            if len(v) == 3:
                return f"0{v[0]}:{v[1:]}"
            elif len(v) == 4:
                return f"{v[:2]}:{v[2:]}"
            elif len(v) == 1 or len(v) == 2:
                return f"{v.zfill(2)}:00"
            elif ":" in str(val):
                return str(val)
            return "00:00"

        if not df_a.empty and len(p_sel) == 2:
            df_a['data'] = pd.to_datetime(df_a['data'], errors='coerce').dt.date
            df_f = df_a[(df_a['data'] >= p_sel[0]) & (df_a['data'] <= p_sel[1])].copy()
            
            if f_area != "Todas": df_f = df_f[df_f['area'] == f_area]
            if f_turno != "Todos": df_f = df_f[df_f['turno'] == f_turno]
            
            ordem_turno_map = {"Não definido": 0, "Dia": 1, "Noite": 2}
            df_f['turno_idx'] = df_f['turno'].map(ordem_turno_map).fillna(0)
            
            with c_pdf: st.download_button("📥 PDF", gerar_pdf_periodo(df_f, p_sel[0], p_sel[1]), f"Relatorio_U2T_{p_sel[0]}.pdf")
            with c_xls: st.download_button("📊 Excel", to_excel_native(df_f), f"Relatorio_U2T_{p_sel[0]}.xlsx")
            
            with st.form("form_agenda_principal_lote"):
                edits_por_secao = {}
                
                for d in sorted(df_f['data'].dropna().unique()):
                    st.markdown(f"#### 🗓️ {d.strftime('%d/%m/%Y')}")
                    areas_para_exibir = ORDEM_AREAS if f_area == "Todas" else [f_area]
                    for area in areas_para_exibir:
                        df_area_f = df_f[(df_f['data'] == d) & (df_f['area'] == area)].sort_values(by='turno_idx')
                        if not df_area_f.empty:
                            st.markdown(f"<p class='area-header'>📍 {area}</p>", unsafe_allow_html=True)
                            
                            df_area_f['Nº OS'] = df_area_f['numero_os'].astype(str).replace(['None', 'nan', 'None.0'], '')
                            df_area_f['Nº OS'] = df_area_f['Nº OS'].str.replace('.0', '', regex=False)
                            
                            df_editor_base = df_area_f.set_index('id')
                            
                            cols_para_editor = [c for c in ['realizado', 'Nº OS', 'area', 'turno', 'prefixo', 'inicio_disp', 'fim_disp', 'executor', 'descricao', 'id_chamado'] if c in df_editor_base.columns]
                            
                            df_view_agenda = df_editor_base[cols_para_editor].copy()
                            for _c_hora in ("inicio_disp", "fim_disp"):
                                if _c_hora in df_view_agenda.columns:
                                    df_view_agenda[_c_hora] = df_view_agenda[_c_hora].apply(_para_time)

                            edited_df = st.data_editor(
                                df_view_agenda, 
                                column_config={
                                    "realizado": st.column_config.CheckboxColumn("OK", width="small"),
                                    "Nº OS": st.column_config.TextColumn("Nº OS", disabled=True),
                                    "area": st.column_config.SelectboxColumn("Área", options=ORDEM_AREAS),
                                    "turno": st.column_config.SelectboxColumn("Turno", options=LISTA_TURNOS),
                                    "inicio_disp": _coluna_hora("Início (Preencher)"),
                                    "fim_disp": _coluna_hora("Fim (Preencher)"),
                                    "executor": st.column_config.TextColumn("Executor"),
                                    "id_chamado": None
                                }, 
                                hide_index=False, use_container_width=True, key=f"ed_ted_{d}_{area}"
                            )
                            edits_por_secao[f"{d}_{area}"] = (df_editor_base, edited_df, cols_para_editor)

                btn_salvar_agenda = st.form_submit_button("💾 Salvar Alterações da Agenda", type="primary", use_container_width=True)

            if btn_salvar_agenda:
                with engine.connect() as conn:
                    for sec_key, (df_orig, df_edit, cols_ed) in edits_por_secao.items():
                        for row_id, row in df_edit.iterrows():
                            t_inicio = _hora_para_texto(row['inicio_disp'])
                            t_fim = _hora_para_texto(row['fim_disp'])

                            conn.execute(text("""
                                UPDATE tarefas SET 
                                realizado = :r, area = :ar, turno = :t, prefixo = :p, 
                                inicio_disp = :i, fim_disp = :f, 
                                executor = :ex, descricao = :ds 
                                WHERE id = :id AND empresa_id = :eid
                            """), {
                                "r": bool(row['realizado']), "ar": str(row['area']), "t": str(row['turno']), 
                                "p": str(row['prefixo']), "i": t_inicio, 
                                "f": t_fim, "ex": str(row['executor']), 
                                "ds": str(row['descricao']), "id": int(row_id),
                                "eid": str(emp_id)
                            })
                            if row['realizado'] and pd.notnull(row['id_chamado']):
                                try: 
                                    conn.execute(text("UPDATE chamados SET status = 'Concluído' WHERE id = :ic AND empresa_id = :eid"), 
                                                 {"ic": int(row['id_chamado']), "eid": str(emp_id)})
                                except Exception: 
                                    pass
                    conn.commit()
                # Força a limpeza do cache e recarregamento imediato para refletir os horários formatados na tela
                st.cache_data.clear()
                st.success("✅ Alterações salvas com sucesso na Agenda Principal!")
                time_module.sleep(0.3)
                st.rerun()

    elif "Cadastro Direto" in aba_ativa:
        st.subheader("📝 Agendamento Direto & Planos Master")
        
        if "sub_aba_idx" not in st.session_state:
            st.session_state.sub_aba_idx = 0
            
        abas_nomes = ["📝 Agendamento Direto", "📚 Gerenciar Planos Master", "⚡ Gerar OS em Lote (Planos)"]
        
        cols_abas = st.columns(3)
        for idx_aba, nome_aba in enumerate(abas_nomes):
            ativo = (st.session_state.sub_aba_idx == idx_aba)
            tipo_botao = "primary" if ativo else "secondary"
            if cols_abas[idx_aba].button(nome_aba, key=f"topo_aba_btn_{idx_aba}", use_container_width=True, type=tipo_botao):
                st.session_state.sub_aba_idx = idx_aba
                st.rerun()
            
        sub_aba_escolhida = st.session_state.sub_aba_idx
        st.divider()

        if sub_aba_escolhida == 0:
            
            # --- 1. NOTIFICAÇÃO DE SUCESSO E NÚMERO DA OS ---
            if "os_gerada_agora" in st.session_state:
                os_info = st.session_state.os_gerada_agora
                st.success(f"✅ SERVIÇO AGENDADO! A OS Gerada foi a de Nº {os_info}")
                st.info(f"### 📋 ANOTE O Nº DA SUA OS: **{os_info}**")
                del st.session_state.os_gerada_agora

            with st.form("form_sync_oculto_cadastro", clear_on_submit=True):
                payload_cadastro = st.text_input("payload_cadastro", key="payload_cadastro_aba", label_visibility="collapsed")
                btn_sync_cad = st.form_submit_button("SyncCadastroDireto", use_container_width=True)

                if btn_sync_cad and payload_cadastro:
                    import json
                    try:
                        dados_brutos = json.loads(payload_cadastro)
                        # Garante compatibilidade caso venha em lista ou dicionário único
                        dados_cad = dados_brutos[0] if isinstance(dados_brutos, list) else dados_brutos
                        
                        nova_os = obter_proxima_os(engine, emp_id)
                        h_prox, o_prox = obter_medidor_proximo(engine, emp_id, dados_cad['prefixo'], dados_cad['data'])
                        desc_com_medidor = f"{dados_cad['descricao']} | [Leitura Ref: Horímetro {h_prox}h, Odômetro {o_prox}km]"

                        with engine.connect() as conn:
                            conn.execute(
                                text("INSERT INTO tarefas (data, executor, prefixo, inicio_disp, fim_disp, descricao, area, tipo_os, turno, plano_id, origem, empresa_id, numero_os) VALUES (:dt, :ex, :pr, :ti, :tf, :ds, :ar, :tp, :tu, NULL, 'Direto', :eid, :nos)"),
                                {
                                    "dt": dados_cad['data'], "ex": dados_cad['executor'], "pr": dados_cad['prefixo'],
                                    "ti": dados_cad['inicio'], "tf": dados_cad['fim'],
                                    "ds": desc_com_medidor, "ar": dados_cad['area'], "tp": dados_cad['tipo_os'],
                                    "tu": dados_cad['turno'], "eid": str(emp_id), "nos": nova_os
                                }
                            )
                            conn.commit()
                        
                        st.session_state.os_gerada_agora = nova_os
                        st.cache_data.clear()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erro ao salvar: {e}")

            opcoes_area_html = "".join([f'<option value="{a}">{a}</option>' for a in ORDEM_AREAS])
            opcoes_turno_html = "".join([f'<option value="{t}">{t}</option>' for t in LISTA_TURNOS])
            opcoes_tipo_html = "".join([f'<option value="{tp}">{tp}</option>' for tp in LISTA_TIPOS_OS])
            hoje_str = datetime.now().strftime("%Y-%m-%d")

            st.components.v1.html(f"""
                <div style="display:none;">{time_module.time()}</div>
                <style>
                    body {{ font-family: 'Segoe UI', sans-serif; color: {TK['text']}; color-scheme: {TK['scheme']}; padding: 5px; margin: 0; }}
                    label {{ font-size: 13px; font-weight: 600; margin-bottom: 4px; display: block; color: {TK['text']}; }}
                    input, select, textarea {{ width: 100%; padding: 6px 10px; margin-bottom: 12px; border: 1px solid {TK['border']}; border-radius: 6px; box-sizing: border-box; font-size: 14px; background: {TK['input_bg']}; color: {TK['input_text']}; }}
                    input:focus, select:focus, textarea:focus {{ border-color: {TK['accent']}; outline: none; box-shadow: 0 0 0 1px {TK['accent']}; }}
                    .grid-5 {{ display: grid; grid-template-columns: 1fr 1fr 1fr 1fr 1fr; gap: 10px; }}
                    .grid-4 {{ display: grid; grid-template-columns: 1fr 1fr 2fr; gap: 10px; }}
                    .btn-container {{ text-align: right; margin-top: 5px; }}
                    button {{ padding: 8px 16px; background: {TK['btn_bg']}; color: {TK['btn_text']}; font-weight: bold; border: none; border-radius: 6px; cursor: pointer; transition: 0.2s; font-size: 14px; width: auto; display: inline-block; }}
                    button:hover {{ background: {TK['btn_hover']}; }}
                    #msg-feedback {{ margin-top: 10px; padding: 10px; border-radius: 6px; display: none; text-align: center; font-size: 14px; font-weight: bold; }}
                </style>
                <div id="form-container">
                    <div class="grid-5">
                        <div><label>Data</label><input type="date" id="off_data" value="{hoje_str}"></div>
                        <div><label>Prefixo</label><input type="text" id="off_pref" placeholder="Ex: 1025"></div>
                        <div><label>Área</label><select id="off_area">{opcoes_area_html}</select></div>
                        <div><label>Turno</label><select id="off_turno">{opcoes_turno_html}</select></div>
                        <div><label>Tipo</label><select id="off_tipo">{opcoes_tipo_html}</select></div>
                    </div>
                    <div class="grid-4">
                        <div><label>Início (Opcional)</label><input type="time" id="off_ini" value="00:00"></div>
                        <div><label>Fim (Opcional)</label><input type="time" id="off_fim" value="00:00"></div>
                        <div><label>Executor (Opcional)</label><input type="text" id="off_exec" placeholder="Nome"></div>
                    </div>
                    <label>Descrição</label><textarea id="off_desc" rows="3" placeholder="Descreva o serviço a ser agendado..."></textarea>
                    
                    <div class="btn-container">
                        <button onclick="enviar()">Confirmar Agendamento</button>
                    </div>
                    <div id="msg-feedback"></div>
                </div>
                <script>
                    function enviar() {{
                        const payload = {{
                            tipo: "agendamento_direto",
                            data: document.getElementById('off_data').value,
                            executor: document.getElementById('off_exec').value.trim(),
                            prefixo: document.getElementById('off_pref').value.trim(),
                            area: document.getElementById('off_area').value,
                            inicio: document.getElementById('off_ini').value,
                            fim: document.getElementById('off_fim').value,
                            descricao: document.getElementById('off_desc').value.trim(),
                            turno: document.getElementById('off_turno').value,
                            tipo_os: document.getElementById('off_tipo').value
                        }};
                        
                        const feedback = document.getElementById('msg-feedback');
                        if(!payload.prefixo || !payload.descricao) {{
                            feedback.style.display = 'block'; feedback.style.background = '#FFCDD2'; feedback.style.color = '#B71C1C'; feedback.innerText = "⚠️ Preencha obrigatoriamente o Prefixo e a Descrição."; return;
                        }}

                        if(navigator.onLine) {{
                            const doc = window.parent.document;
                            const inputOffline = doc.querySelector('input[aria-label="payload_cadastro"]');
                            
                            if (inputOffline) {{
                                const btn = inputOffline.closest('div[data-testid="stForm"]').querySelector('button');
                                if (btn) {{
                                    let setVal = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                                    setVal.call(inputOffline, JSON.stringify([payload])); 
                                    inputOffline.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                    
                                    feedback.style.display = 'block'; feedback.style.background = '#C8E6C9'; feedback.style.color = '#2E7D32'; feedback.innerText = "Agendando online...";
                                    setTimeout(() => {{ btn.click(); }}, 150);
                                }}
                            }}
                        }} else {{
                            const req = indexedDB.open("Up2Today_OfflineDB", 1);
                            req.onsuccess = function(e) {{
                                const db = e.target.result;
                                db.transaction(["fila_offline"], "readwrite").objectStore("fila_offline").add(payload);
                                feedback.style.display = 'block'; feedback.style.background = '#C8E6C9'; feedback.style.color = '#2E7D32'; feedback.innerText = "📶 Salvo Offline! A OS será gerada quando a internet voltar.";
                                document.getElementById('off_pref').value = ''; document.getElementById('off_desc').value = '';
                            }};
                        }}
                    }}
                </script>
            """, height=410)
            
            # --- LISTA GERAL COM A COLUNA Nº OS READICIONADA ---
            st.divider()
            st.subheader("📋 Lista geral de serviços")
            df_lista = carregar_tarefas_empresa(emp_id)
            
            if not df_lista.empty:
                df_lista['data'] = pd.to_datetime(df_lista['data'], errors='coerce').dt.date
                df_lista['Nº OS'] = df_lista['numero_os'].astype(str).replace(['None', 'nan', 'None.0'], 'S/N').str.replace('.0', '', regex=False)
                df_lista['Exc'] = False
                
                cols_ed = ['Exc', 'Nº OS', 'data', 'turno', 'executor', 'prefixo', 'inicio_disp', 'fim_disp', 'descricao', 'area', 'id']
                
                df_lista_view = df_lista[cols_ed].copy()
                for _c_hora in ("inicio_disp", "fim_disp"):
                    df_lista_view[_c_hora] = df_lista_view[_c_hora].apply(_para_time)
                ed_l = st.data_editor(
                    df_lista_view, 
                    hide_index=True, 
                    use_container_width=True, 
                    key="ed_lista_servicos_direto",
                    column_config={
                        "Nº OS": st.column_config.TextColumn("Nº OS", disabled=True),
                        "inicio_disp": _coluna_hora("Início"),
                        "fim_disp": _coluna_hora("Fim")
                    }
                )
                
                if st.button("🗑️ Excluir Selecionados", key="btn_excluir_servicos_direto"):
                    with engine.connect() as conn:
                        for i in ed_l[ed_l['Exc']==True]['id'].tolist(): 
                            conn.execute(text("DELETE FROM tarefas WHERE id = :id AND empresa_id = :eid"), {"id": int(i), "eid": str(emp_id)})
                        conn.commit()
                    st.cache_data.clear()
                    st.warning("🗑️ Itens excluídos.")
                    st.rerun()
                    
                if st.session_state.get("ed_lista_servicos_direto") and st.session_state.ed_lista_servicos_direto.get("edited_rows"):
                    COLUNAS_PERMITIDAS_TAREFAS = {"data", "turno", "executor", "prefixo", "inicio_disp", "fim_disp", "descricao", "area"}
                    with engine.connect() as conn:
                        for idx, changes in st.session_state.ed_lista_servicos_direto["edited_rows"].items():
                            rid = int(df_lista.iloc[int(idx)]['id'])
                            for col, val in changes.items():
                                if col in COLUNAS_PERMITIDAS_TAREFAS: 
                                    valor_salvo = _hora_para_texto(val) if col in ("inicio_disp", "fim_disp") else str(val)
                                    conn.execute(text(f"UPDATE tarefas SET {col} = :v WHERE id = :i AND empresa_id = :eid"), {"v": valor_salvo, "i": rid, "eid": str(emp_id)})
                        conn.commit()
                    st.cache_data.clear()
                    st.rerun()
                    
        elif sub_aba_escolhida == 1:
            st.markdown("### 📚 Gestão de Planos Master e Serviços")
            st.info("💡 Cadastre o plano, defina a periodicidade, a área e adicione os serviços.")
            
            # --- FORMULÁRIO 1: CRIAR O PLANO MASTER COM ÁREA E ESTADO REATIVO ---
            with st.form("form_novo_plano", clear_on_submit=True):
                st.markdown("#### ➕ Criar Novo Plano Master")
                p_nome = st.text_input("Nome do Plano (Ex: Preventiva Quinzenal)")
                p_tipo = st.selectbox("Tipo de Plano / OS", ["Preventiva", "Preditiva", "Checklist"])
                p_area = st.selectbox("Área do Plano", ORDEM_AREAS, key="select_area_master")
                
                c_p1, c_p2 = st.columns(2)
                p_criterio = c_p1.selectbox("Critério de Periodicidade", ["Dias", "Horímetro", "Odômetro"], key="select_criterio_master")
                
                if p_criterio == "Dias":
                    val_padrao = 30
                    lbl_int = "Valor do Intervalo (Ex: 15 ou 30 dias)"
                elif p_criterio == "Horímetro":
                    val_padrao = 250
                    lbl_int = "Valor do Intervalo (Ex: 250 horas)"
                else:
                    val_padrao = 10000
                    lbl_int = "Valor do Intervalo (Ex: 10.000 km)"
                
                p_intervalo = c_p2.number_input(lbl_int, min_value=1, value=val_padrao, step=1, key="input_val_intervalo")
                p_prefs = st.text_input("Prefixos dos Veículos Vinculados (Separe por vírgula, ex: 101, 102, 103)")
                
                if st.form_submit_button("💾 Salvar Novo Plano Master"):
                    if p_nome and p_prefs:
                        with engine.connect() as conn:
                            conn.execute(
                                text("""
                                    INSERT INTO planos_master (empresa_id, nome_plano, tipo_os, area, prefixo, tipo_criterio, intervalo_valor) 
                                    VALUES (:eid, :nome, :tipo, :area, :pref, :crit, :ival)
                                """),
                                {
                                    "eid": str(emp_id), "nome": p_nome, "tipo": p_tipo, "area": p_area,
                                    "pref": p_prefs.strip(), "crit": p_criterio, "ival": int(p_intervalo)
                                }
                            )
                            conn.commit()
                        st.cache_data.clear()
                        st.success("✅ Plano Master criado com sucesso!")
                        st.rerun()
                    else:
                        st.warning("Preencha o nome do plano e informe ao menos um veículo/prefixo.")

            st.divider()

            # --- FORMULÁRIO 2: ADICIONAR SERVIÇOS ---
            st.markdown("#### ➕ Adicionar Serviços a um Plano Existente")
            
            df_m_box = pd.read_sql(text("SELECT id, nome_plano, tipo_os FROM planos_master WHERE empresa_id = :eid"), engine, params={"eid": str(emp_id)})
            
            if not df_m_box.empty:
                mapa_planos = {f"{row['nome_plano']} ({row['tipo_os']})": row['id'] for _, row in df_m_box.iterrows()}
                plano_selecionado_nome = st.selectbox("Selecione o Plano Master para adicionar serviço", list(mapa_planos.keys()))
                id_plano_ativo = mapa_planos[plano_selecionado_nome]
                
                tipo_do_plano_atual = df_m_box[df_m_box['id'] == id_plano_ativo].iloc[0]['tipo_os']

                with st.container(border=True):
                    s_desc = st.text_input("Descrição do Serviço Específico (Ex: Medição de Vibração)", key="input_desc_servico_master")
                    
                    retorna_val = False
                    min_tol, max_tol = 0.0, 0.0
                    
                    if tipo_do_plano_atual == "Preditiva":
                        retorna_val = st.checkbox("Este serviço retorna valor medido?", key="chk_retorna_valor_master")
                        if retorna_val:
                            col_m1, col_m2 = st.columns(2)
                            min_tol = col_m1.number_input("Mínimo Tolerável", value=0.0, key="num_min_toleravel")
                            max_tol = col_m2.number_input("Máximo Tolerável", value=0.0, key="num_max_toleravel")
                    elif tipo_do_plano_atual == "Checklist":
                        st.caption("ℹ️ Este item será avaliado como Conforme (C) ou Não Conforme (NC) na baixa da OS.")

                    if st.button("➕ Adicionar Serviço ao Plano", type="primary", key="btn_add_servico_direto_master"):
                        if s_desc:
                            with engine.connect() as conn:
                                conn.execute(
                                    text("INSERT INTO servicos_plano (plano_id, descricao_servico, retorna_valor, min_toleravel, max_toleravel) VALUES (:pid, :desc, :ret, :minv, :maxv)"),
                                    {"pid": id_plano_ativo, "desc": s_desc, "ret": retorna_val, "minv": min_tol, "maxv": max_tol}
                                )
                                conn.commit()
                            st.cache_data.clear()
                            st.success("✅ Serviço adicionado com sucesso ao plano!")
                            st.rerun()
                        else:
                            st.warning("Digite a descrição do serviço.")
            else:
                st.info("Cadastre um Plano Master acima para poder inserir serviços nele.")

            st.divider()
            st.subheader("📋 Planos Cadastrados (Clique para Expandir e Gerenciar)")
            
            # --- LISTAGEM COM ACORDEÃO SEGURO ---
            df_planos_master = carregar_planos_master_empresa(emp_id)
            
            if not df_planos_master.empty:
                with st.container(key="container_lista_planos_master"):
                    for _, plano in df_planos_master.iterrows():
                        pid = plano['id']
                        p_nome = plano['nome_plano']
                        p_tipo = plano['tipo_os']
                        p_area = plano.get('area', 'Mecânica')
                        p_crit = plano['tipo_criterio']
                        p_ival = plano['intervalo_valor']
                        p_veiculos = plano['prefixo']
                        
                        if p_crit == "Odômetro":
                            texto_periodicidade = f"A cada {p_ival:,} km".replace(",", ".")
                        elif p_crit == "Horímetro":
                            texto_periodicidade = f"A cada {p_ival} horas"
                        else:
                            texto_periodicidade = f"A cada {p_ival} dias"

                        with st.expander(f"📦 {p_nome} — [{p_tipo} | {p_area}] | {texto_periodicidade}"):
                            col_info, col_b1, col_b2 = st.columns([0.6, 0.2, 0.2])
                            with col_info:
                                st.markdown(f"**Área:** `{p_area}` | **Veículos Vinculados:** `{p_veiculos}`")
                            with col_b1:
                                btn_edita = st.button("✏️ Editar Plano", key=f"edit_p_{pid}", use_container_width=True)
                            with col_b2:
                                btn_exclui = st.button("🗑️ Excluir Plano", key=f"del_p_{pid}", use_container_width=True)
                                
                            if btn_exclui:
                                with engine.connect() as conn:
                                    conn.execute(text("DELETE FROM servicos_plano WHERE plano_id = :pid"), {"pid": int(pid)})
                                    conn.execute(text("DELETE FROM planos_master WHERE id = :pid"), {"pid": int(pid)})
                                    conn.commit()
                                st.cache_data.clear()
                                st.warning("Plano excluído com sucesso!")
                                st.rerun()

                            if btn_edita:
                                st.session_state[f"editando_{pid}"] = True

                            if st.session_state.get(f"editando_{pid}", False):
                                with st.form(f"form_edicao_plano_{pid}"):
                                    novo_nome = st.text_input("Alterar Nome do Plano", value=p_nome)
                                    nova_area = st.selectbox("Área", ORDEM_AREAS, index=ORDEM_AREAS.index(p_area) if p_area in ORDEM_AREAS else 0)
                                    nc1, nc2 = st.columns(2)
                                    novo_crit = nc1.selectbox("Critério", ["Dias", "Horímetro", "Odômetro"], index=["Dias", "Horímetro", "Odômetro"].index(p_crit) if p_crit in ["Dias", "Horímetro", "Odômetro"] else 0)
                                    novo_ival = nc2.number_input("Intervalo", value=int(p_ival), min_value=1)
                                    novo_veiculos = st.text_input("Veículos Vinculados", value=p_veiculos)
                                    
                                    c_salvar, c_cancelar = st.columns(2)
                                    if c_salvar.form_submit_button("💾 Salvar"):
                                        with engine.connect() as conn:
                                            conn.execute(
                                                text("UPDATE planos_master SET nome_plano = :nome, area = :area, tipo_criterio = :crit, intervalo_valor = :ival, prefixo = :pref WHERE id = :pid"),
                                                {"nome": novo_nome, "area": nova_area, "crit": novo_crit, "ival": int(novo_ival), "pref": novo_veiculos, "pid": int(pid)}
                                            )
                                            conn.commit()
                                        st.session_state[f"editando_{pid}"] = False
                                        st.cache_data.clear()
                                        st.success("✅ Plano atualizado com sucesso!")
                                        st.rerun()
                                    if c_cancelar.form_submit_button("❌ Cancelar"):
                                        st.session_state[f"editando_{pid}"] = False
                                        st.rerun()
                                        
                            st.divider()
                            st.markdown("##### 🛠️ Serviços deste Plano:")
                            
                            df_servicos_vinculados = pd.read_sql(text("SELECT id, descricao_servico, retorna_valor, min_toleravel, max_toleravel FROM servicos_plano WHERE plano_id = :pid"), engine, params={"pid": int(pid)})
                            
                            if not df_servicos_vinculados.empty:
                                for _, serv in df_servicos_vinculados.iterrows():
                                    sid = serv['id']
                                    s_desc = serv['descricao_servico']
                                    s_ret = serv['retorna_valor']
                                    s_min = serv['min_toleravel']
                                    s_max = serv['max_toleravel']
                                    
                                    with st.container(border=True):
                                        cs1, cs2, cs3 = st.columns([0.65, 0.17, 0.18])
                                        
                                        info_resumo = s_desc
                                        if s_ret:
                                            info_resumo += f" *(Retorna Valor | Mín: {s_min} | Máx: {s_max})*"
                                            
                                        cs1.markdown(f"• {info_resumo}")
                                        
                                        edit_serv = cs2.button("✏️ Editar", key=f"edit_serv_{sid}", use_container_width=True)
                                        del_serv = cs3.button("🗑️ Excluir", key=f"del_serv_{sid}", use_container_width=True)
                                        
                                        if del_serv:
                                            with engine.connect() as conn:
                                                conn.execute(text("DELETE FROM servicos_plano WHERE id = :sid"), {"sid": int(sid)})
                                                conn.commit()
                                            st.cache_data.clear()
                                            st.success("Serviço removido do plano!")
                                            st.rerun()
                                            
                                        if edit_serv:
                                            st.session_state[f"editando_serv_{sid}"] = True
                                            
                                        if st.session_state.get(f"editando_serv_{sid}", False):
                                            with st.form(f"form_edit_serv_{sid}"):
                                                novo_desc_serv = st.text_input("Descrição do Serviço", value=s_desc)
                                                novo_ret_serv = st.checkbox("Retorna valor medido?", value=bool(s_ret))
                                                
                                                novo_min_serv, novo_max_serv = float(s_min or 0), float(s_max or 0)
                                                if novo_ret_serv:
                                                    cm1, cm2 = st.columns(2)
                                                    novo_min_serv = cm1.number_input("Novo Mínimo", value=float(s_min or 0))
                                                    novo_max_serv = cm2.number_input("Novo Máximo", value=float(s_max or 0))
                                                    
                                                bs_salvar, bs_cancel = st.columns(2)
                                                if bs_salvar.form_submit_button("💾 Salvar"):
                                                    with engine.connect() as conn:
                                                        conn.execute(
                                                            text("UPDATE servicos_plano SET descricao_servico = :desc, retorna_valor = :ret, min_toleravel = :minv, max_toleravel = :maxv WHERE id = :sid"),
                                                            {"desc": novo_desc_serv, "ret": novo_ret_serv, "minv": novo_min_serv, "maxv": novo_max_serv, "sid": int(sid)}
                                                        )
                                                        conn.commit()
                                                    st.session_state[f"editando_serv_{sid}"] = False
                                                    st.cache_data.clear()
                                                    st.success("✅ Serviço atualizado!")
                                                    st.rerun()
                                                if bs_cancel.form_submit_button("❌ Cancelar"):
                                                    st.session_state[f"editando_serv_{sid}"] = False
                                                    st.rerun()
                            else:
                                st.info("⚠️ Nenhum serviço foi vinculado a este plano ainda.")
            else:
                st.info("Nenhum plano cadastrado.")

        else:
            st.markdown("### ⚡ Geração Automática de Ordens de Serviço em Lote")
            
            c_info_lote, c_btn_exec_lote = st.columns([0.75, 0.25])
            with c_info_lote:
                st.info("💡 Acompanhe os vencimentos de planos por veículo e defina os dados. **Dica de Horários:** Digite apenas os números (ex: 800, salva como 08:00).")
            with c_btn_exec_lote:
                with st.popover("➕ Novo Executor", use_container_width=True):
                    novo_ex_lote = st.text_input("Nome do Executor", key="input_novo_exec_lote_aba")
                    if st.button("Cadastrar", key="btn_cad_exec_lote_aba"):
                        if novo_ex_lote.strip():
                            try:
                                with engine.connect() as conn:
                                    conn.execute(text("""
                                        CREATE TABLE IF NOT EXISTS executores (
                                            id SERIAL PRIMARY KEY,
                                            empresa_id VARCHAR(50),
                                            nome VARCHAR(100)
                                        )
                                    """))
                                    conn.execute(
                                        text("INSERT INTO executores (empresa_id, nome) VALUES (:eid, :nome)"),
                                        {"eid": str(emp_id), "nome": novo_ex_lote.strip()}
                                    )
                                    conn.commit()
                                st.success(f"Executor cadastrado!")
                                time_module.sleep(0.3)
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erro: {e}")
                        else:
                            st.warning("Digite um nome.")

            # Injeta CSS para diminuir a fonte da tabela e otimizar o espaço para caber tudo sem rolar para o lado
            st.markdown("""
                <style>
                    div[data-testid="stDataEditor"] table {
                        font-size: 11.5px !important;
                    }
                    div[data-testid="stDataEditor"] td div,
                    div[data-testid="stDataEditor"] th div {
                        padding: 2px 4px !important;
                    }
                    div[data-testid="stDataEditor"] div[data-baseweb="input"] input,
                    div[data-testid="stDataEditor"] td div {
                        color: #2E7D32 !important;
                        font-weight: 700 !important;
                    }
                </style>
            """, unsafe_allow_html=True)

            def formatar_hora_simples(val):
                if not val or str(val).strip() in ["None", "nan", ""]:
                    return "00:00"
                v = ''.join(filter(str.isdigit, str(val)))
                if len(v) == 3:
                    return f"0{v[0]}:{v[1:]}"
                elif len(v) == 4:
                    return f"{v[:2]}:{v[2:]}"
                elif len(v) == 1 or len(v) == 2:
                    return f"{v.zfill(2)}:00"
                elif ":" in str(val):
                    return str(val)
                return "00:00"

            # Busca a lista unificada de executores do banco
            executores_cadastrados = [""]
            try:
                with engine.connect() as conn:
                    conn.execute(text("""
                        CREATE TABLE IF NOT EXISTS executores (
                            id SERIAL PRIMARY KEY,
                            empresa_id VARCHAR(50),
                            nome VARCHAR(100)
                        )
                    """))
                    conn.commit()
                df_exec_db = pd.read_sql(text("SELECT DISTINCT nome as executor FROM executores WHERE empresa_id = :eid UNION SELECT DISTINCT executor FROM tarefas WHERE empresa_id = :eid AND executor IS NOT NULL AND executor != '' ORDER BY executor ASC"), engine, params={"eid": str(emp_id)})
                if not df_exec_db.empty:
                    executores_cadastrados += df_exec_db['executor'].tolist()
            except Exception:
                pass

            try:
                df_planos_dash = carregar_planos_master_empresa(emp_id)
                if not df_planos_dash.empty:
                    lista_status_frota = []
                    df_medidores_all = carregar_medidores_empresa(emp_id)
                    df_tarefas_all = carregar_tarefas_empresa(emp_id)
                    
                    for _, p in df_planos_dash.iterrows():
                        prefs = [x.strip() for x in str(p['prefixo']).split(",") if x.strip()]
                        crit = p['tipo_criterio']
                        intervalo_limite = float(p['intervalo_valor'])
                        area_padrao_plano = p.get('area', 'Mecânica')
                        
                        for pref in prefs:
                            med_veiculo = df_medidores_all[df_medidores_all['prefixo'].astype(str).str.lower() == str(pref).lower()] if not df_medidores_all.empty else pd.DataFrame()
                            med_hor_reg, med_odo_reg, data_med_reg = 0.0, 0.0, "-"
                            if not med_veiculo.empty:
                                primeira_med = med_veiculo.iloc[0]
                                med_hor_reg = float(primeira_med.get('horimetro') or 0.0)
                                med_odo_reg = float(primeira_med.get('odometro') or 0.0)
                                data_med_reg = str(primeira_med.get('data_leitura') or "-")

                            tarefas_veiculo = df_tarefas_all[
                                (df_tarefas_all['prefixo'].astype(str).str.lower() == str(pref).lower()) & 
                                (df_tarefas_all['descricao'].astype(str).str.contains(str(p['nome_plano']), case=False, na=False))
                            ] if not df_tarefas_all.empty else pd.DataFrame()
                            
                            os_hor_reg, os_odo_reg, data_os_reg, numero_os_recente, tarefa_id_recente, exec_atual, turno_atual, inicio_atual, fim_atual, area_atual, data_atual = 0.0, 0.0, "-", "-", None, "", "Não definido", "00:00", "00:00", area_padrao_plano, datetime.now().date()
                            
                            if not tarefas_veiculo.empty:
                                pendente_veiculo = tarefas_veiculo[tarefas_veiculo['realizado'] == False]
                                if not pendente_veiculo.empty:
                                    t_recente = pendente_veiculo.iloc[0]
                                    numero_os_recente = str(t_recente.get('numero_os') or "").replace('.0', '')
                                    tarefa_id_recente = t_recente.get('id')
                                    exec_atual = str(t_recente.get('executor') or "")
                                    turno_atual = str(t_recente.get('turno') or "Não definido")
                                    inicio_atual = str(t_recente.get('inicio_disp') or "00:00")
                                    fim_atual = str(t_recente.get('fim_disp') or "00:00")
                                    area_atual = str(t_recente.get('area') or area_padrao_plano)
                                    if pd.notnull(t_recente.get('data')):
                                        data_atual = pd.to_datetime(t_recente.get('data')).date()
                                else:
                                    primeira_tarefa = tarefas_veiculo[tarefas_veiculo['realizado'] == True]
                                    if not primeira_tarefa.empty:
                                        t_recente = primeira_tarefa.iloc[0]
                                        numero_os_recente = str(t_recente.get('numero_os') or "").replace('.0', '')
                                        tarefa_id_recente = t_recente.get('id')
                                        data_os_reg = str(t_recente.get('data') or "-")
                                        desc_os = str(t_recente.get('descricao') or "")
                                        try:
                                            if "Horímetro:" in desc_os: os_hor_reg = float(desc_os.split("Horímetro:")[1].split("h")[0].strip())
                                            if "Odômetro:" in desc_os: os_odo_reg = float(desc_os.split("Odômetro:")[1].split("km")[0].strip())
                                        except Exception: pass

                            tem_leitura_sistema = True if crit == "Dias" or med_hor_reg > 0 or os_hor_reg > 0 or med_odo_reg > 0 or os_odo_reg > 0 else False

                            if crit == "Horímetro":
                                ultima_leitura_geral, data_leitura_geral = (med_hor_reg, data_med_reg) if med_hor_reg >= os_hor_reg else (os_hor_reg, data_os_reg)
                            elif crit == "Odômetro":
                                ultima_leitura_geral, data_leitura_geral = (med_odo_reg, data_med_reg) if med_odo_reg >= os_odo_reg else (os_odo_reg, data_os_reg)
                            else:
                                ultima_leitura_geral, data_leitura_geral = 0.0, data_med_reg if data_med_reg != "-" else data_os_reg

                            ultima_preventiva_val = os_hor_reg if crit == "Horímetro" else (os_odo_reg if crit == "Odômetro" else 0.0)

                            atual_val = ultima_leitura_geral
                            if crit in ["Horímetro", "Odômetro"]:
                                if not tem_leitura_sistema:
                                    saldo_restante, proxima_preventiva_val = 0.0, 0.0
                                elif ultima_preventiva_val > 0 and atual_val >= ultima_preventiva_val:
                                    rodado_desde_ultima = atual_val - ultima_preventiva_val
                                    saldo_restante = intervalo_limite - (rodado_desde_ultima % intervalo_limite)
                                    if saldo_restante <= 0: saldo_restante = intervalo_limite
                                    blocos = int(rodado_desde_ultima // intervalo_limite) + 1
                                    proxima_preventiva_val = ultima_preventiva_val + (blocos * intervalo_limite)
                                else:
                                    saldo_restante = intervalo_limite - (atual_val % intervalo_limite)
                                    if saldo_restante == 0: saldo_restante = intervalo_limite
                                    proxima_preventiva_val = atual_val + saldo_restante
                            else:
                                saldo_restante, proxima_preventiva_val = intervalo_limite, 0.0
                            
                            lista_status_frota.append({
                                "Plano": p['nome_plano'], 
                                "Tipo": p['tipo_os'], 
                                "Nº OS": numero_os_recente if numero_os_recente != "" else "-",
                                "_id_tarefa": tarefa_id_recente,
                                "Veículo": pref, 
                                "Critério": crit, 
                                "Intervalo Padrão": int(intervalo_limite),
                                "Última Leitura": f"{ultima_leitura_geral:,.1f}".replace(",", ".") if (crit != "Dias" and ultima_leitura_geral > 0) else ("-" if crit == "Dias" else "⚠️ Sem Leitura"),
                                "Última Preventiva (Leitura)": f"{ultima_preventiva_val:,.1f}".replace(",", ".") if (crit != "Dias" and ultima_preventiva_val > 0) else "-",
                                "Próxima Preventiva": f"{proxima_preventiva_val:,.1f} {'km' if crit=='Odômetro' else 'h'}".replace(",", ".") if (crit != "Dias" and proxima_preventiva_val > 0) else "-",
                                "Saldo Restante": f"{saldo_restante:,.1f} {'km' if crit=='Odômetro' else 'h' if crit=='Horímetro' else 'dias'}".replace(",", ".") if (crit == "Dias" or tem_leitura_sistema) else "Aguardando",
                                # Campos operacionais com valores reais recuperados:
                                "Área": area_atual,
                                "Turno": turno_atual,
                                "Executor": exec_atual,
                                "Início": inicio_atual,
                                "Fim": fim_atual,
                                "Data Agendada": data_atual,
                                "_saldo_ordem": saldo_restante
                            })

                    df_gen = pd.DataFrame(lista_status_frota)
                    if not df_gen.empty:
                        df_gen = df_gen.sort_values(by="_saldo_ordem", ascending=True).drop(columns=["_saldo_ordem"])
                        if 'Gerar OS' not in df_gen.columns: df_gen.insert(0, 'Gerar OS', False)

                        df_gen['Gerar OS'] = df_gen.apply(lambda r: False if str(r['Nº OS']) != "-" else r['Gerar OS'], axis=1)

                        with st.form("form_geracao_lote_os"):
                            ed_gen = st.data_editor(
                                df_gen,
                                column_config={
                                    "Gerar OS": st.column_config.CheckboxColumn("Gerar", width="small"),
                                    "Plano": st.column_config.TextColumn("Plano", width="medium", disabled=True),
                                    "Tipo": st.column_config.TextColumn("Tipo", width="small", disabled=True),
                                    "Nº OS": st.column_config.TextColumn("Nº OS", width="small", disabled=True),
                                    "_id_tarefa": None,
                                    "Veículo": st.column_config.TextColumn("Veículo", width="small", disabled=True),
                                    "Critério": st.column_config.TextColumn("Critério", width="small", disabled=True),
                                    "Intervalo Padrão": st.column_config.NumberColumn("Intervalo", width="small"),
                                    "Última Leitura": st.column_config.TextColumn("Últ. Leitura", width="small", disabled=True),
                                    "Última Preventiva (Leitura)": st.column_config.TextColumn("Últ. Prev.", width="small", disabled=True),
                                    "Próxima Preventiva": st.column_config.TextColumn("Prox. Prev.", width="small", disabled=True),
                                    "Saldo Restante": st.column_config.TextColumn("Saldo", width="small", disabled=True),
                                    # Campos editáveis compactos:
                                    "Área": st.column_config.SelectboxColumn("Área", options=ORDEM_AREAS, width="small"),
                                    "Turno": st.column_config.SelectboxColumn("Turno", options=LISTA_TURNOS, width="small"),
                                    "Executor": st.column_config.SelectboxColumn("Executor", options=executores_cadastrados, width="small"),
                                    "Início": st.column_config.TextColumn("Início", width="small"),
                                    "Fim": st.column_config.TextColumn("Fim", width="small"),
                                    "Data Agendada": st.column_config.DateColumn("Data", width="small")
                                },
                                hide_index=True, use_container_width=True, key="editor_geracao_lote"
                            )
                            btn_gerar_lote = st.form_submit_button("🚀 Gerar OSs Selecionadas e/ ou Salvar Alterações", type="primary", use_container_width=True)

                        if btn_gerar_lote:
                            with engine.connect() as conn:
                                for _, r in ed_gen.iterrows():
                                    t_inicio = formatar_hora_simples(r['Início'])
                                    t_fim = formatar_hora_simples(r['Fim'])
                                    
                                    if r['Gerar OS'] == True and str(r['Nº OS']) == "-":
                                        v_os = obter_proxima_os(engine, emp_id)
                                        h_prox, o_prox = obter_medidor_proximo(engine, emp_id, r['Veículo'], str(r['Data Agendada']))
                                        desc_final_os = f"Plano Preventivo: {r['Plano']} | Critério: {r['Critério']} | [Leitura Ref: Horímetro {h_prox}h, Odômetro {o_prox}km]"
                                        
                                        conn.execute(
                                            text("""
                                                INSERT INTO tarefas (data, executor, prefixo, inicio_disp, fim_disp, descricao, area, tipo_os, turno, origem, empresa_id, numero_os, realizado) 
                                                VALUES (:dt, :ex, :pr, :ti, :tf, :ds, :ar, :tp, :tu, 'Automático', :eid, :nos, False)
                                            """),
                                            {
                                                "dt": str(r['Data Agendada']), 
                                                "ex": str(r['Executor'] or 'A definir'), 
                                                "pr": str(r['Veículo']), 
                                                "ti": t_inicio, 
                                                "tf": t_fim, 
                                                "ds": desc_final_os, 
                                                "ar": str(r['Área'] or 'Mecânica'), 
                                                "tp": str(r['Tipo']),
                                                "tu": str(r['Turno'] or 'Não definido'),
                                                "eid": str(emp_id), 
                                                "nos": v_os
                                            }
                                        )
                                    elif pd.notnull(r.get('_id_tarefa')) and str(r['Nº OS']) != "-":
                                        conn.execute(
                                            text("""
                                                UPDATE tarefas 
                                                SET data = :dt, executor = :ex, prefixo = :pr, inicio_disp = :ti, fim_disp = :tf, area = :ar, turno = :tu
                                                WHERE id = :id AND empresa_id = :eid
                                            """),
                                            {
                                                "dt": str(r['Data Agendada']),
                                                "ex": str(r['Executor'] or 'A definir'),
                                                "pr": str(r['Veículo']),
                                                "ti": t_inicio,
                                                "tf": t_fim,
                                                "ar": str(r['Área'] or 'Mecânica'),
                                                "tu": str(r['Turno'] or 'Não definido'),
                                                "id": int(r['_id_tarefa']),
                                                "eid": str(emp_id)
                                            }
                                        )
                                conn.commit()
                            st.cache_data.clear()
                            st.success("✅ Alterações salvas / novas Ordens de Serviço geradas com sucesso!")
                            time_module.sleep(0.5)
                            st.rerun()
                    else:
                        st.info("Nenhum veículo vinculado aos planos cadastrados.")
                else:
                    st.info("Nenhum plano master cadastrado para monitoramento.")
            except Exception as e:
                st.error(f"Erro ao carregar dados: {e}")
                
    elif "Alimentar Horímetros" in aba_ativa:
        st.subheader("⚡ Alimentação de Horímetros e Odômetros da Frota")
        st.info("💡 Alimente regularmente as leituras para que o sistema cruze com as datas de realização das OSs. Você também pode extrair a lista em Excel abaixo.")
        
        with st.form("form_medidor", clear_on_submit=True):
            mc1, mc2, mc3 = st.columns(3)
            m_pref = mc1.text_input("Prefixo do Veículo/Equipamento")
            m_data = mc2.date_input("Data da Leitura", datetime.now())
            m_hor = mc3.number_input("Horímetro (h)", min_value=0.0, step=1.0)
            m_odo = st.number_input("Odômetro (km)", min_value=0.0, step=1.0)
            
            if st.form_submit_button("💾 Salvar Leitura"):
                if m_pref:
                    with engine.connect() as conn:
                        conn.execute(
                            text("INSERT INTO medidores_frota (empresa_id, prefixo, data_leitura, horimetro, odometro) VALUES (:eid, :pref, :dt, :hor, :odo)"),
                            {"eid": str(emp_id), "pref": m_pref, "dt": str(m_data), "hor": m_hor, "odo": m_odo}
                        )
                        conn.commit()
                    st.cache_data.clear()
                    st.success("✅ Leitura de medidor salva com sucesso!")
                    st.rerun()
                else:
                    st.warning("Informe o prefixo do veículo.")

        st.divider()
        st.subheader("📋 Lista de Leituras Acumuladas")
        
        df_med = carregar_medidores_empresa(emp_id)
        if not df_med.empty:
            st.dataframe(df_med, use_container_width=True, hide_index=True)
            
            # Botão de Exportação para Excel
            excel_bytes = to_excel_native(df_med)
            st.download_button(
                label="📊 Exportar Leituras para Excel",
                data=excel_bytes,
                file_name="medidores_frota.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        else:
            st.info("Nenhuma leitura de medidor registrada até o momento.")

    elif "Chamados Oficina" in aba_ativa:
        c_tit, c_actions = st.columns([0.6, 0.4])
        with c_tit: 
            st.subheader("📥 Aprovação de Chamados")
            
        with st.popover("💡 Como usar os Chamados?"):
            st.markdown("""
                ### 📥 Guia Rápido - Chamados
                1. **Novo Executor:** Se o mecânico não estiver na lista, clique em **+ Novo Executor** no topo para adicioná-lo à base.
                2. **Configuração:** Ajuste a Área, Tipo de OS, selecione o Executor na lista suspensa e insira os horários.
                3. **Regra dos Horários:** 
                   - Digite apenas os números (ex: 800, Salva como 08:00)
                   - Exemplo: 1430, Salva como 14:30
                   - Deixou padrão ou vazio, Salva como 00:00
                4. **Finalizar:** Marque a coluna **OK** nos chamados desejados e clique no botão **💾 Salvar e Processar Agendamentos em Lote** na parte inferior.
            """)

        # Aviso destacado em azul no padrão do site
        st.info("💡 **Dica de Preenchimento:** Digite apenas os números nos horários (ex: 800, Salva como 08:00).")

        col_espaco, col_btn1, col_btn2 = st.columns([0.45, 0.28, 0.27])
        with col_btn1:
            with st.popover("➕ Novo Executor", use_container_width=True):
                novo_ex_input = st.text_input("Nome do Novo Executor/Mecânico", key="input_novo_exec_rapido")
                if st.button("Cadastrar Executor", key="btn_cad_exec_rapido"):
                    if novo_ex_input.strip():
                        try:
                            with engine.connect() as conn:
                                conn.execute(text("""
                                    CREATE TABLE IF NOT EXISTS executores (
                                        id SERIAL PRIMARY KEY,
                                        empresa_id VARCHAR(50),
                                        nome VARCHAR(100)
                                    )
                                """))
                                conn.execute(
                                    text("INSERT INTO executores (empresa_id, nome) VALUES (:eid, :nome)"),
                                    {"eid": str(emp_id), "nome": novo_ex_input.strip()}
                                )
                                conn.commit()
                            st.success(f"Executor '{novo_ex_input.strip()}' cadastrado com sucesso!")
                            if 'df_ap_work' in st.session_state: del st.session_state.df_ap_work
                            time_module.sleep(0.5)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erro ao cadastrar: {e}")
                    else:
                        st.warning("Digite um nome válido.")
        with col_btn2:
            if st.button("🔄 Atualizar", use_container_width=True, key="btn_refresh_chamados"):
                if 'df_ap_work' in st.session_state: 
                    del st.session_state.df_ap_work
                st.rerun()
            
        df_p = pd.read_sql(text("SELECT id, data_solicitacao, motorista, prefixo, descricao FROM chamados WHERE status = 'Pendente' AND empresa_id = :eid ORDER BY id DESC"), engine, params={"eid": str(emp_id)})
        
        if not df_p.empty:
            if 'df_ap_work' not in st.session_state:
                df_p['Aprovar'] = False
                df_p['prefixo'] = df_p['prefixo'].astype(str)
                df_p['descricao'] = df_p['descricao'].astype(str)
                df_p['motorista'] = df_p['motorista'].astype(str)
                df_p['Tipo_OS'] = "Corretiva"
                df_p['Executor'] = ""
                df_p['Area_Destino'] = "Mecânica"
                df_p['Data_Programada'] = datetime.now().date()
                df_p['Inicio'] = "00:00"
                df_p['Fim'] = "00:00"
                
                colunas_ordenadas = ['Aprovar', 'prefixo', 'descricao', 'motorista', 'Tipo_OS', 'Area_Destino', 'Executor', 'Data_Programada', 'Inicio', 'Fim', 'data_solicitacao', 'id']
                st.session_state.df_ap_work = df_p[colunas_ordenadas]

            executores_cadastrados = [""]
            try:
                with engine.connect() as conn:
                    conn.execute(text("""
                        CREATE TABLE IF NOT EXISTS executores (
                            id SERIAL PRIMARY KEY,
                            empresa_id VARCHAR(50),
                            nome VARCHAR(100)
                        )
                    """))
                    conn.commit()

                df_exec_db = pd.read_sql(text("SELECT DISTINCT nome as executor FROM executores WHERE empresa_id = :eid UNION SELECT DISTINCT executor FROM tarefas WHERE empresa_id = :eid AND executor IS NOT NULL AND executor != '' ORDER BY executor ASC"), engine, params={"eid": str(emp_id)})
                if not df_exec_db.empty:
                    executores_cadastrados += df_exec_db['executor'].tolist()
            except Exception:
                pass
            
            executores_atuais_tabela = st.session_state.df_ap_work['Executor'].dropna().unique().tolist()
            for ex in executores_atuais_tabela:
                if ex and ex not in executores_cadastrados:
                    executores_cadastrados.append(ex)

            def formatar_hora_simples(val):
                if not val or str(val).strip() in ["None", "nan", ""]:
                    return "00:00"
                v = ''.join(filter(str.isdigit, str(val)))
                if len(v) == 3:
                    return f"0{v[0]}:{v[1:]}"
                elif len(v) == 4:
                    return f"{v[:2]}:{v[2:]}"
                elif len(v) == 1 or len(v) == 2:
                    return f"{v.zfill(2)}:00"
                elif ":" in str(val):
                    return str(val)
                return "00:00"

            with st.form("form_lote_chamados"):
                df_ap_view = st.session_state.df_ap_work.copy()
                for _c_hora in ("Inicio", "Fim"):
                    df_ap_view[_c_hora] = df_ap_view[_c_hora].apply(_para_time)
                ed_c = st.data_editor(
                    df_ap_view, 
                    hide_index=True, 
                    use_container_width=True, 
                    column_config={
                        "Aprovar": st.column_config.CheckboxColumn("OK", width="small"), 
                        "prefixo": st.column_config.TextColumn("Veículo", width="small", disabled=True),
                        "descricao": st.column_config.TextColumn("Descrição", width="large", disabled=True),
                        "motorista": st.column_config.TextColumn("Solicitante", width="small", disabled=True),
                        "Tipo_OS": st.column_config.SelectboxColumn("Tipo", options=LISTA_TIPOS_OS, width="small"),
                        "Area_Destino": st.column_config.SelectboxColumn("Área", options=ORDEM_AREAS, width="small"), 
                        "Executor": st.column_config.SelectboxColumn("Executor", options=executores_cadastrados, width="small"),
                        "Data_Programada": st.column_config.DateColumn("Data", width="small", help="Data da OS na Agenda quando não houver janela especificada."), 
                        "Inicio": _coluna_hora("Início"),
                        "Fim": _coluna_hora("Fim"),
                        "data_solicitacao": None, 
                        "id": None
                    }, 
                    key="editor_chamados_lote"
                )
                st.caption("ℹ️ Marque **OK** nos chamados. Para pedir uma janela à Logística, clique em **Especificar janela**. "
                           "Sem janela, a OS entra na Agenda na data da tabela.")
                col_janela, col_proc = st.columns(2)
                btn_janela = col_janela.form_submit_button("🚛 Especificar janela", use_container_width=True)
                btn_processar = col_proc.form_submit_button("💾 Salvar e Processar Agendamentos em Lote", type="primary", use_container_width=True)

            janelas = st.session_state.get("janelas_chamados", {})

            if btn_janela:
                marcados = ed_c[ed_c['Aprovar'] == True]
                if marcados.empty:
                    st.warning("⚠️ Marque a caixa 'OK' em ao menos um chamado antes de especificar a janela.")
                else:
                    _dialogo_especificar_janela(
                        [{"id": int(r['id']), "prefixo": str(r['prefixo']), "descricao": str(r['descricao']),
                          "tipo_os": str(r['Tipo_OS'])} for _, r in marcados.iterrows()],
                        emp_id
                    )

            if janelas:
                st.markdown("#### 🚛 Janelas especificadas")
                st.caption("Valem para os chamados marcados com OK ao processar. Para alterar, marque o chamado e clique em *Especificar janela* de novo.")
                mapa_prefixo = {int(r['id']): str(r['prefixo']) for _, r in st.session_state.df_ap_work.iterrows()}
                for cid_j, spec_j in list(janelas.items()):
                    cj1, cj2 = st.columns([0.88, 0.12])
                    cj1.markdown(f"**{mapa_prefixo.get(cid_j, '?')} · chamado #{cid_j}** — {_resumo_spec(spec_j)}")
                    if cj2.button("🗑️", key=f"jan_rm_{cid_j}", help="Remover esta janela"):
                        janelas.pop(cid_j, None)
                        st.rerun()

            if btn_processar:
                selecionados = ed_c[ed_c['Aprovar'] == True]

                if selecionados.empty:
                    st.warning("⚠️ Marque a caixa 'OK' em ao menos um chamado antes de processar.")
                else:
                    # Exibe feedback visual imediato na tela para o usuário saber que está processando
                    with st.spinner("⏳ Processando lote de chamados e salvando... Por favor, aguarde."):
                        try:
                            n_janelas = 0
                            n_agenda = 0
                            novas_solicitacoes = []
                            with engine.connect() as conn:
                                proxima_os = obter_proxima_os(engine, emp_id)
                                for _, r in selecionados.iterrows():
                                    cid = int(r['id'])
                                    j = janelas.get(cid)

                                    # Janela não urgente: a OS só entra na Agenda quando a Logística definir a data
                                    if j is not None and j["tipo"] != "urgente":
                                        dados_j = {
                                            **j, "prefixo": str(r['prefixo']), "id_chamado": cid,
                                            "tipo_os": str(r['Tipo_OS']), "area": str(r['Area_Destino']),
                                            "executor": str(r['Executor'])
                                        }
                                        sid_j = _criar_solicitacao(engine, conn, emp_id, usuario_ativo, dados_j)
                                        novas_solicitacoes.append({**dados_j, "sid": sid_j})
                                        n_janelas += 1
                                        continue

                                    # Demais casos: a OS entra direto na Agenda (urgente ou sem janela especificada)
                                    v_os = proxima_os + n_agenda
                                    h_prox, o_prox = obter_medidor_proximo(engine, emp_id, r['prefixo'], r['Data_Programada'])
                                    desc_com_med = f"{r['descricao']} | [Leitura Ref: Horímetro {h_prox}h, Odômetro {o_prox}km]"
                                    id_tarefa = conn.execute(
                                        text("""
                                            INSERT INTO tarefas (data, executor, prefixo, inicio_disp, fim_disp, descricao, area, tipo_os, turno, id_chamado, origem, empresa_id, numero_os)
                                            VALUES (:dt, :ex, :pr, :ti, :tf, :ds, :ar, :tp, 'Não definido', :ic, 'Chamado', :eid, :nos)
                                            RETURNING id
                                        """),
                                        {
                                            "dt": str(r['Data_Programada']), "ex": str(r['Executor']), "pr": str(r['prefixo']),
                                            "ti": _hora_para_texto(r['Inicio']), "tf": _hora_para_texto(r['Fim']),
                                            "ds": desc_com_med, "ar": str(r['Area_Destino']), "tp": str(r['Tipo_OS']),
                                            "ic": cid, "eid": str(emp_id), "nos": v_os
                                        }
                                    ).scalar()
                                    n_agenda += 1
                                    conn.execute(
                                        text("UPDATE chamados SET status = 'Agendado' WHERE id = :id AND empresa_id = :eid"),
                                        {"id": cid, "eid": str(emp_id)}
                                    )
                                    if j is not None:  # urgente: avisa a Logística (ciência ou objeção)
                                        dados_j = {
                                            **j, "prefixo": str(r['prefixo']), "id_chamado": cid,
                                            "tipo_os": str(r['Tipo_OS']), "area": str(r['Area_Destino']),
                                            "executor": str(r['Executor']), "tarefa_existente": (int(id_tarefa), int(v_os))
                                        }
                                        sid_j = _criar_solicitacao(engine, conn, emp_id, usuario_ativo, dados_j)
                                        novas_solicitacoes.append({**dados_j, "sid": sid_j})
                                        n_janelas += 1

                                conn.commit()

                            aviso_email = _notificar_novas_solicitacoes(engine, emp_id, usuario_ativo, novas_solicitacoes)

                            if 'df_ap_work' in st.session_state: del st.session_state.df_ap_work
                            if 'analises_halley' in st.session_state: del st.session_state.analises_halley
                            st.session_state.pop("editor_chamados_lote", None)
                            st.session_state.pop("janelas_chamados", None)

                            st.cache_data.clear()
                            st.success(f"✅ Chamados processados: {n_agenda} direto na Agenda e {n_janelas} solicitação(ões) de janela enviada(s) à Logística. {aviso_email}".strip())
                            time_module.sleep(1.5)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erro ao processar lote: {e}")
        else: 
            st.info("Nenhum chamado pendente no momento.")
            
    elif "Solicitações de Janelas" in aba_ativa:
        pagina_solicitacoes_logistica(engine, emp_id, usuario_ativo, st.session_state["perfil"])

    elif "Chat Mr. Halley" in aba_ativa:
        st.subheader("🤖 Conversar com Mr. Halley - Telemetria & IA")
        st.caption("Tire dúvidas técnicas sobre falhas, consulte históricos ou solicite a abertura de OS diretamente pelo chat.")

        URL_AVATAR_HALLEY = _avatar_halley()

        if "mensagens_chat_halley" not in st.session_state:
            st.session_state.mensagens_chat_halley = [
                {
                    "role": "assistant",
                    "content": "Olá! Sou o Mr. Halley, seu assistente técnico de manutenção. Como posso te ajudar com os veículos da frota hoje?"
                }
            ]

        for msg in st.session_state.mensagens_chat_halley:
            avatar = URL_AVATAR_HALLEY if msg["role"] == "assistant" else None
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

        if prompt_user := st.chat_input("Digite um sintoma, dúvida técnica ou peça para abrir uma OS..."):
            st.session_state.mensagens_chat_halley.append({"role": "user", "content": prompt_user})
            with st.chat_message("user"):
                st.markdown(prompt_user)

            with st.chat_message("assistant", avatar=URL_AVATAR_HALLEY):
                with st.spinner("Mr. Halley processando..."):
                    resposta = responder_chat_mr_halley(prompt_user, emp_id)
                    st.markdown(resposta)
            
            st.session_state.mensagens_chat_halley.append({"role": "assistant", "content": resposta})
            st.rerun()
            
    elif "Indicadores" in aba_ativa:
        st.subheader("📊 Painel de Performance Operacional")
        st.info("💡 **Dica:** Utilize esses dados para identificar gargalos e planejar a capacidade da oficina.")
        
        query_ind = text("SELECT area, realizado, data, inicio_disp, fim_disp FROM tarefas WHERE empresa_id = :eid")
        df_ind = pd.read_sql(query_ind, engine, params={"eid": str(emp_id)})
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Serviços por Área**")
            st.caption("Mapeia quais setores da oficina (Mecânica, Elétrica, Borracharia, etc.) estão recebendo mais ordens de serviço.")
            if not df_ind.empty:
                st.bar_chart(df_ind['area'].value_counts(), color=COR_OURO) 
            else:
                st.caption("Nenhum dado encontrado.")
                
        with c2: 
            if not df_ind.empty:
                df_st = df_ind['realizado'].map({True: 'Concluído', False: 'Pendente'}).value_counts()
                st.markdown("**Status de Conclusão**")
                st.caption("Mostra a proporção entre os serviços que já receberam baixa técnica (Concluídos) e os que ainda estão na fila (Pendentes).")
                st.bar_chart(df_st, color=COR_OURO) 
                
        st.divider() 
        
        st.markdown("**Desempenho de Lead Time**")
        
        if not df_ind.empty:
            try:
                df_ind['data_dt'] = pd.to_datetime(df_ind['data'], errors='coerce')
                df_ind['Mês'] = df_ind['data_dt'].dt.to_period('M').astype(str)
                
                df_ind['h_inicio'] = pd.to_timedelta(df_ind['inicio_disp'] + ':00', errors='coerce')
                df_ind['h_fim'] = pd.to_timedelta(df_ind['fim_disp'] + ':00', errors='coerce')
                df_ind['lead_time_horas'] = (df_ind['h_fim'] - df_ind['h_inicio']).dt.total_seconds() / 3600
                
                df_valid = df_ind[df_ind['lead_time_horas'] >= 0]
                
                if not df_valid.empty:
                    media_geral_horas = df_valid['lead_time_horas'].mean()
                    
                    col_metrica, col_grafico = st.columns([0.3, 0.7])
                    
                    with col_metrica:
                        if media_geral_horas >= 24:
                            media_geral_dias = media_geral_horas / 24
                            st.metric(label="Média Geral de Retenção", value=f"{media_geral_dias:.1f} Dias")
                        else:
                            st.metric(label="Média Geral de Retenção", value=f"{media_geral_horas:.1f} Horas")
                        st.caption("Tempo médio total que um veículo passa retido em manutenção, do início à baixa técnica.")
                            
                    with col_grafico:
                        st.caption("Evolução Mensal (Média de Horas)")
                        st.caption("Histórico do tempo de retenção ao longo dos meses para avaliar o ganho de eficiência da equipe.")
                        df_lead_time = df_valid.groupby('Mês')['lead_time_horas'].mean().reset_index()
                        df_lead_time = df_lead_time.set_index('Mês')
                        st.line_chart(df_lead_time, color="#C5A059")
                else:
                    st.warning("Aguardando registros com horários válidos para calcular o Lead Time.")
                    
            except Exception as e:
                st.error(f"Erro ao processar gráfico de evolução: {e}")
        else:
            st.warning("Sem dados de tarefas disponíveis para calcular indicadores de evolução.")

    elif "Minha Equipe" in aba_ativa:
        if usuario_ativo != "bruno":
            st.error("🚫 Acesso restrito apenas ao Usuário Master.")
            st.stop()
            
        st.subheader("👥 Gestão de Equipe e Acessos")
        st.info("💡 **Segurança:** As senhas são criptografadas e não podem ser lidas por ninguém. Para alterar a senha de um integrante, use o formulário de redefinição abaixo.")
        
        col_cad, col_reset = st.columns(2)

        with col_cad:
            with st.expander("➕ Novo Integrante", expanded=True):
                with st.form("f_u", clear_on_submit=True):
                    u = st.text_input("Login")
                    s = st.text_input("Senha", type="password")
                    p = st.selectbox("Cargo", ["motorista", "pcm", "logistica", "admin"])
                    email_novo = st.text_input("E-mail (opcional, para avisos)")
                    if st.form_submit_button("Criar Acesso"):
                        if u and s:
                            senha_hash = gerar_hash_senha(s)
                            with engine.connect() as conn:
                                conn.execute(text("INSERT INTO usuarios (login, senha, perfil, empresa_id, email) VALUES (:u, :s, :p, :eid, :em)"), 
                                             {"u": u.lower().strip(), "s": senha_hash, "p": p, "eid": str(emp_id), "em": email_novo.strip().lower() or None})
                                conn.commit()
                            st.success("Acesso criado com sucesso!")
                            st.rerun()
                        else:
                            st.warning("Preencha todos os campos.")

        with col_reset:
            with st.expander("🔑 Redefinir Senha de Integrante", expanded=True):
                df_users_list = pd.read_sql(text("SELECT login FROM usuarios WHERE empresa_id = :eid ORDER BY login ASC"), engine, params={"eid": str(emp_id)})
                lista_logins = df_users_list['login'].tolist() if not df_users_list.empty else []
                
                with st.form("form_reset_senha", clear_on_submit=True):
                    user_alvo = st.selectbox("Selecionar Usuário", lista_logins) if lista_logins else None
                    nova_senha_input = st.text_input("Nova Senha", type="password")
                    
                    if st.form_submit_button("Atualizar Senha"):
                        if user_alvo and nova_senha_input:
                            novo_hash = gerar_hash_senha(nova_senha_input)
                            with engine.connect() as conn:
                                conn.execute(
                                    text("UPDATE usuarios SET senha = :p WHERE login = :u AND empresa_id = :eid"),
                                    {"p": novo_hash, "u": user_alvo, "eid": str(emp_id)}
                                )
                                conn.commit()
                            st.success(f"Senha de **{user_alvo}** alterada com sucesso!")
                        else:
                            st.warning("Selecione o usuário e digite a nova senha.")
                    
        st.divider()
        st.subheader("Integrantes Cadastrados")
        
        df_users = pd.read_sql(text("SELECT id, login, perfil as cargo, email FROM usuarios WHERE empresa_id = :eid"), engine, params={"eid": str(emp_id)})
        
        if not df_users.empty:
            df_users['Exc'] = False
            ed_users = st.data_editor(
                df_users[['Exc', 'login', 'cargo', 'email', 'id']], 
                hide_index=True, 
                use_container_width=True, 
                column_config={
                    "id": None, 
                    "Exc": st.column_config.CheckboxColumn("Excluir", width="small"), 
                    "cargo": st.column_config.SelectboxColumn("Cargo", options=["motorista", "pcm", "logistica", "admin"]),
                    "email": st.column_config.TextColumn("E-mail (avisos)")
                }, 
                key="editor_equipe"
            )
            
            if st.button("🗑️ Excluir Selecionados da Equipe"):
                usuarios_para_deletar = ed_users[ed_users['Exc'] == True]['id'].tolist()
                if usuarios_preventivas_para_deletar := usuarios_para_deletar:
                    with engine.connect() as conn:
                        for u_id in usuarios_para_deletar: 
                            conn.execute(text("DELETE FROM usuarios WHERE id = :id AND empresa_id = :eid"), {"id": int(u_id), "eid": str(emp_id)})
                        conn.commit()
                    st.warning("Integrantes removidos.")
                    time_module.sleep(1)
                    st.rerun()

            if st.session_state.editor_equipe.get("edited_rows"):
                COLUNAS_PERMITIDAS_USUARIOS = {"perfil": "perfil", "login": "login", "cargo": "perfil", "email": "email"}
                with engine.connect() as conn:
                    for idx, changes in st.session_state.editor_equipe["edited_rows"].items():
                        uid = int(df_users.iloc[idx]['id'])
                        for col, val in changes.items():
                            col_real = COLUNAS_PERMITIDAS_USUARIOS.get(col)
                            if col_real == "perfil":
                                conn.execute(text("UPDATE usuarios SET perfil = :v WHERE id = :i AND empresa_id = :eid"), {"v": str(val).strip(), "i": uid, "eid": str(emp_id)})
                            elif col_real == "login":
                                conn.execute(text("UPDATE usuarios SET login = :v WHERE id = :i AND empresa_id = :eid"), {"v": str(val).lower().strip(), "i": uid, "eid": str(emp_id)})
                            elif col_real == "email":
                                conn.execute(text("UPDATE usuarios SET email = :v WHERE id = :i AND empresa_id = :eid"), {"v": (str(val).lower().strip() or None) if val is not None else None, "i": uid, "eid": str(emp_id)})
                    conn.commit()
                st.rerun()

if st.session_state.get("logado") and "empresa" in st.session_state:
    if "Chat Mr. Halley" not in st.session_state.get("opcao_selecionada", ""):
        renderizar_chat_flutuante(st.session_state["empresa"])

    # Chamada do módulo offline devidamente indentada no mesmo bloco
    renderizar_modulo_sincronizacao_offline(emp_id)

# O véu é mantido durante a construção do painel e por um curto intervalo
# adicional para que o navegador tenha tempo de exibir a mensagem de carregamento.
# Nas navegações posteriores, não há espera adicional.
if st.session_state.get("logado", False):
    if not st.session_state.get("_painel_carregado", False):
        st.session_state["_painel_carregado"] = True
    _veu_carregamento.empty()
    components.html("""
    <script>
      const overlay = window.parent.document.getElementById('uy-login-loading-overlay');
      if (overlay) overlay.remove();
    </script>
    """, height=0)
