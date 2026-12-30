/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  docsSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Getting started',
      items: ['install', 'quickstart', 'cli'],
    },
    {
      type: 'category',
      label: 'Library',
      items: [
        'library/overview',
        'library/line-charts',
        'library/bar-charts',
        'library/distributions',
        'library/statistics',
        'library/matrices',
        'library/tables-and-flows',
        'library/three-d',
        'library/diagrams',
        'library/composition',
        'library/styling',
      ],
    },
    {
      type: 'category',
      label: 'Reference',
      items: ['examples', 'repository'],
    },
  ],
};

export default sidebars;
