const { readFileSync } = require('node:fs');

exports.name = 't3-personal-workflow-router';
exports.inject = ['systemPrompt'];
exports.apply = (ctx, config) => {
  ctx.systemPrompt.section({
    name: exports.name,
    order: ctx.systemPrompt.getSectionOrder('DEPLOYMENT_PERSONA_SUFFIX'),
    text: () => readFileSync(config.entry, 'utf8'),
    interpolate: false,
  });
};
