'use strict';
// 旧形式(porter)と新形式(job_porter)の職業IDを吸収する。人物IDは生成せず、
// ゲーム参照先の名簿から実在の人物を選ぶための補助に留める。
const normalizeJob = job => typeof job === 'string' && job.startsWith('job_') ? job.slice(4) : job;

// view は C.view(state)、selected はその状態の selected 配列を渡す。
function selectedByJob(view, selected, name) {
  return view.roster.find(r => normalizeJob(r.job) === name && selected.includes(r.id))?.id;
}

module.exports = {normalizeJob, selectedByJob};
