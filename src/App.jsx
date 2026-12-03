import portfolioContent from './portfolio-content.js';

export default function App() {
  const { practiceCase } = portfolioContent;

  return (
    <>
      <header className="site-header">
        <div className="container header-inner">
          <a className="wordmark" href="#about" aria-label="포트폴리오 첫 화면으로 이동">
            <span className="wordmark-mark" aria-hidden="true" />
            <span>세무회계 포트폴리오</span>
          </a>
          <nav aria-label="페이지 내비게이션">
            <a href="#about">소개</a>
            <a href="#credentials">자격</a>
            <a href="#practice">실습 사례</a>
          </nav>
        </div>
      </header>

      <main>
        <section className="hero container" id="about" aria-labelledby="hero-title">
          <div className="hero-copy">
            <p className="eyebrow">TAX &amp; ACCOUNTING · 신입 지원</p>
            <h1 id="hero-title">차근히 배우고,<br />책임감 있게 마무리합니다.</h1>
            <p className="hero-intro">{portfolioContent.intro}</p>
            <div className="hero-actions">
              <a className="button button-primary" href="#credentials">보유 자격 보기</a>
              <a className="text-link" href="#practice">학습용 사례 보기</a>
            </div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <span className="art-orbit art-orbit-one" />
            <span className="art-orbit art-orbit-two" />
            <span className="art-leaf art-leaf-one" />
            <span className="art-leaf art-leaf-two" />
            <span className="art-dot" />
            <span className="art-caption">책임감 · 꾸준한 학습</span>
          </div>
        </section>

        <section className="section section-about" aria-labelledby="about-title">
          <div className="container about-grid">
            <div>
              <p className="eyebrow">ABOUT</p>
              <h2 id="about-title">기초를 다지고,<br />맡은 일에 책임을 더합니다.</h2>
            </div>
            <div className="about-detail">
              <p>의류학과를 졸업했고, 회계·세무 관련 자격을 통해 기초를 다졌습니다. 세무사무소 업무를 차근히 익히고 맡은 일을 책임감 있게 마무리하겠습니다.</p>
              <dl className="education-detail">
                <div>
                  <dt>전공</dt>
                  <dd>{portfolioContent.education.major}</dd>
                </div>
                <div>
                  <dt>학력</dt>
                  <dd>{portfolioContent.education.status}</dd>
                </div>
                <div>
                  <dt>강점</dt>
                  <dd>{portfolioContent.strength}</dd>
                </div>
              </dl>
            </div>
          </div>
        </section>

        <section className="section container" id="credentials" aria-labelledby="credentials-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">QUALIFICATIONS</p>
              <h2 id="credentials-title">보유 자격</h2>
            </div>
            <p>회계·세무 기초를 다지며 취득한 자격입니다.</p>
          </div>
          <div className="credential-grid">
            {portfolioContent.certifications.map((certification) => (
              <article className="credential-card" key={certification}>
                <h3>{certification}</h3>
                <span className="credential-mark" aria-hidden="true" />
              </article>
            ))}
          </div>
        </section>

        <section className="section practice-section" id="practice" aria-labelledby="practice-title">
          <div className="container">
            <div className="section-heading practice-heading">
              <div>
                <p className="eyebrow">PRACTICE CASE</p>
                <h2 id="practice-title">{practiceCase.title}</h2>
              </div>
              <span className="practice-tag">{practiceCase.subtitle}</span>
            </div>
            <p className="practice-disclaimer">{practiceCase.disclaimer}</p>
            <p className="practice-description">{practiceCase.description}</p>
            <div className="transaction-table-wrap">
              <table className="transaction-table">
                <caption className="sr-only">가상 매입·매출 거래 자료와 증빙 확인 상태</caption>
                <thead>
                  <tr>
                    <th scope="col">일자</th>
                    <th scope="col">구분</th>
                    <th scope="col">거래 내용</th>
                    <th scope="col">금액</th>
                    <th scope="col">증빙 확인</th>
                  </tr>
                </thead>
                <tbody>
                  {practiceCase.transactions.map((transaction) => (
                    <tr key={transaction.date}>
                      <td data-label="일자">{transaction.date}</td>
                      <td data-label="구분">{transaction.type}</td>
                      <td data-label="거래 내용">{transaction.description}</td>
                      <td className="amount-cell" data-label="금액">{transaction.amount.toLocaleString('ko-KR')}원</td>
                      <td data-label="증빙 확인">
                        <span className={`evidence-status ${transaction.evidence === '확인 필요' ? 'is-pending' : ''}`}>
                          {transaction.evidence}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="totals-row" aria-label="자료 합계">
              <p><span>매입 합계</span><strong>{practiceCase.totals.purchases.toLocaleString('ko-KR')}원</strong></p>
              <p><span>매출 합계</span><strong>{practiceCase.totals.sales.toLocaleString('ko-KR')}원</strong></p>
            </div>
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <div className="container footer-inner">
          <span>세무회계 신입 지원 포트폴리오</span>
          <span>기초부터 성실하게 배우겠습니다.</span>
        </div>
      </footer>
    </>
  );
}
