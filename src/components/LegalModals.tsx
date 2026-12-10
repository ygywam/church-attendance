import React from 'react';

interface ModalProps {
  open: boolean;
  onClose: () => void;
}

export const TermsModal: React.FC<ModalProps> = ({ open, onClose }) => {
  if (!open) return null;
  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <h3 style={{ textAlign: 'left', marginBottom: 12 }}>📜 이용약관</h3>
        <div style={{ fontSize: 14, color: '#334155', lineHeight: 1.7 }}>
          <p>본 시스템은 회정교회 소그룹 출석, 기도제목, 사역보고 및 명단 관리를 위해 제작된 내부 전용 웹앱입니다.</p>
          <p>허가된 교회 교사 및 관리자만 로그인하여 사용할 수 있으며, 열람한 성도 정보는 교회 사역 목적 외의 용도로 사용할 수 없습니다.</p>
        </div>
        <div style={{ textAlign: 'right', marginTop: 16 }}>
          <button type="button" className="btn-primary" onClick={onClose}>
            닫기
          </button>
        </div>
      </div>
    </div>
  );
};

export const PrivacyModal: React.FC<ModalProps> = ({ open, onClose }) => {
  if (!open) return null;
  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <h3 style={{ textAlign: 'left', marginBottom: 12 }}>🔒 개인정보 처리방침</h3>
        <div style={{ fontSize: 14, color: '#334155', lineHeight: 1.7 }}>
          <p>수집 항목: 성도 이름, 성별, 생년월일(음/양력), 연락처, 주소, 소속 소그룹, 출석 및 기도제목 기록.</p>
          <p>보관 및 접근: 모든 데이터는 회정교회 전용 Supabase 데이터베이스에 안전하게 저장되며, 권한이 부여된 담당자만 조회·편집할 수 있습니다.</p>
        </div>
        <div style={{ textAlign: 'right', marginTop: 16 }}>
          <button type="button" className="btn-primary" onClick={onClose}>
            닫기
          </button>
        </div>
      </div>
    </div>
  );
};
