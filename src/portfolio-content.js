const transactions = [
  {
    date: '2026-04-02',
    type: '매입',
    description: '사무용품 구입 예시',
    amount: 110_000,
    evidence: '확인',
  },
  {
    date: '2026-04-08',
    type: '매입',
    description: '문구류 구입 예시',
    amount: 55_000,
    evidence: '확인 필요',
  },
  {
    date: '2026-04-12',
    type: '매출',
    description: '매출 거래 예시 A',
    amount: 220_000,
    evidence: '확인',
  },
  {
    date: '2026-04-25',
    type: '매출',
    description: '매출 거래 예시 B',
    amount: 330_000,
    evidence: '확인',
  },
];

const totals = transactions.reduce(
  (result, transaction) => {
    if (transaction.type === '매입') {
      result.purchases += transaction.amount;
    } else {
      result.sales += transaction.amount;
    }

    return result;
  },
  { purchases: 0, sales: 0 },
);

export const portfolioContent = {
  intro:
    '의류학과를 졸업했고, 회계·세무 관련 네 가지 자격을 갖추고 있습니다. 새로운 업무를 차근히 익히고 맡은 일을 책임감 있게 마무리하는 신입 지원자입니다.',
  education: {
    major: '의류학과',
    status: '졸업',
  },
  certifications: ['전산회계 1급', '전산회계 2급', '전산세무 2급', '재경관리사'],
  strength: '책임감',
  practiceCase: {
    title: '월별 매입·매출 자료 정리',
    subtitle: '가상 자료를 사용한 학습용 예시',
    disclaimer:
      '가상 자료로 구성한 학습용 예시이며 실제 근무·신고 사례가 아닙니다. 세무 신고 판단이나 세무 자문을 위한 자료가 아닙니다.',
    description:
      '거래 유형과 증빙 확인 상태를 구분하고, 자료를 정리한 뒤 매입·매출 금액의 단순 합계를 확인하는 흐름을 보여줍니다.',
    transactions,
    totals,
  },
};

export default portfolioContent;
