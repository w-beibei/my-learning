/* Reusable quiz component for lessons.
 *
 * Markup contract:
 *   <div class="quiz" data-answer="2">          <- index of correct option (0-based)
 *     <p class="quiz-tag">预测</p>
 *     <p class="quiz-prompt">…question…</p>
 *     <pre><code>…snippet…</code></pre>        <- optional
 *     <ol class="quiz-options">
 *       <li><button type="button">option</button></li>
 *     </ol>
 *     <p class="quiz-feedback" hidden>…explanation…</p>
 *   </div>
 *
 * On click: marks the chosen option, reveals the explanation, and tags it
 * ok/incorrect so the learner gets an immediate feedback loop.
 */

(function () {
  function initQuiz(root) {
    var answer = parseInt(root.dataset.answer, 10);
    var buttons = Array.prototype.slice.call(root.querySelectorAll('.quiz-options button'));
    var feedback = root.querySelector('.quiz-feedback');

    buttons.forEach(function (btn, index) {
      btn.addEventListener('click', function () {
        var isCorrect = index === answer;

        buttons.forEach(function (b) { b.disabled = true; });
        btn.classList.add(isCorrect ? 'correct' : 'wrong');
        if (!isCorrect && buttons[answer]) buttons[answer].classList.add('correct');

        if (feedback) {
          feedback.hidden = false;
          feedback.classList.add(isCorrect ? 'ok' : 'no');
          var verdict = feedback.querySelector('.quiz-verdict');
          if (!verdict) {
            verdict = document.createElement('strong');
            verdict.className = 'quiz-verdict';
            feedback.insertBefore(verdict, feedback.firstChild);
          }
          verdict.textContent = isCorrect ? '对了。' : '不对。';
        }
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    Array.prototype.forEach.call(document.querySelectorAll('.quiz'), initQuiz);
  });
})();
