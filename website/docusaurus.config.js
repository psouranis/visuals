// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';

const siteUrl = process.env.VISUALS_SITE_URL || 'https://homelab.tail1dde53.ts.net:8504';
const docsUrl = process.env.VISUALS_DOCS_URL || `${siteUrl}/visuals/`;
const repoUrl = process.env.VISUALS_REPO_URL || 'https://homelab.tail1dde53.ts.net:8454/lab/visuals';
const repoLabel = process.env.VISUALS_REPO_LABEL || 'Gitea';
const organizationName = process.env.VISUALS_ORG || 'lab';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Visuals',
  tagline: 'Dark, technical blog figures in the CV palette',
  favicon: 'img/logo.svg',

  future: {
    v4: true,
  },

  url: siteUrl,
  baseUrl: '/visuals/',
  organizationName,
  projectName: 'visuals',

  customFields: {
    repoUrl,
    repoLabel,
    docsUrl,
  },

  onBrokenLinks: 'throw',

  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: './sidebars.js',
          routeBasePath: 'docs',
        },
        blog: false,
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      image: 'img/dashboard-example.png',
      colorMode: {
        defaultMode: 'dark',
        disableSwitch: true,
        respectPrefersColorScheme: false,
      },
      navbar: {
        title: 'Visuals',
        logo: {
          alt: 'Visuals logo',
          src: 'img/logo.svg',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'docsSidebar',
            position: 'left',
            label: 'Docs',
          },
          {
            to: '/docs/quickstart',
            label: 'Quick start',
            position: 'left',
          },
          {
            to: '/docs/examples',
            label: 'Examples',
            position: 'left',
          },
          {
            href: repoUrl,
            label: repoLabel,
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Docs',
            items: [
              {label: 'Introduction', to: '/docs/intro'},
              {label: 'Install', to: '/docs/install'},
              {label: 'Quick start', to: '/docs/quickstart'},
              {label: 'CLI', to: '/docs/cli'},
            ],
          },
          {
            title: 'Library',
            items: [
              {label: 'Overview', to: '/docs/library/overview'},
              {label: 'Line graphs', to: '/docs/library/line-charts'},
              {label: 'Bar plots', to: '/docs/library/bar-charts'},
              {label: 'Distributions', to: '/docs/library/distributions'},
              {label: 'Statistics', to: '/docs/library/statistics'},
              {label: '3D graphs', to: '/docs/library/three-d'},
              {label: 'Diagrams', to: '/docs/library/diagrams'},
            ],
          },
          {
            title: 'Repository',
            items: [
              {label: 'Examples', to: '/docs/examples'},
              {label: repoLabel, href: repoUrl},
            ],
          },
        ],
        copyright: `Visuals docs. Built with Docusaurus.`,
      },
      prism: {
        theme: prismThemes.oneDark,
        darkTheme: prismThemes.oneDark,
        additionalLanguages: ['bash', 'python', 'json', 'diff'],
      },
    }),
};

export default config;
