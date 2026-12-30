import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import useBaseUrl from '@docusaurus/useBaseUrl';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';

import styles from './index.module.css';

const features = [
  {
    title: 'Line graphs',
    body: 'Multiple series, confidence bands, scatter markers, dashed lines, automatic ticks and number formatting.',
    to: '/docs/library/line-charts',
  },
  {
    title: 'Bar plots',
    body: 'Vertical or horizontal bars, grouped series, highlighted values and clean value labels.',
    to: '/docs/library/bar-charts',
  },
  {
    title: 'Distributions',
    body: 'Histograms with KDE overlays, box plots, violins, ECDF, QQ plots and forest plots.',
    to: '/docs/library/distributions',
  },
  {
    title: 'Model evaluation',
    body: 'Regression scatter with confidence bands, residuals, ROC, precision-recall, calibration and confusion matrices.',
    to: '/docs/library/statistics',
  },
  {
    title: 'Matrices and heatmaps',
    body: 'Dense numeric grids or labelled symbol matrices, with colour scales, colourbars and highlighted cells.',
    to: '/docs/library/matrices',
  },
  {
    title: '3D graphs and fields',
    body: 'Surface meshes, 3D scatter, 3D bars, filled contour plots, vector fields and colourbars.',
    to: '/docs/library/three-d',
  },
  {
    title: 'Diagrams',
    body: 'Neural networks, graphs and trees, sequence diagrams, Gantt timelines, state machines, memory and tensor shapes.',
    to: '/docs/library/diagrams',
  },
  {
    title: 'Tables and flows',
    body: 'Readable tables with aligned columns, plus compact flow diagrams with arrows and loop lines.',
    to: '/docs/library/tables-and-flows',
  },
  {
    title: 'Composition',
    body: 'Combine panels, charts, notes and code blocks in one figure with row(), col() and panel().',
    to: '/docs/library/composition',
  },
];

function Feature({title, body, to}) {
  return (
    <Link className={styles.card} to={to}>
      <Heading as="h3">{title}</Heading>
      <p>{body}</p>
      <span className={styles.cardLink}>Read docs</span>
    </Link>
  );
}

function Shot({src, alt, caption}) {
  return (
    <figure className={styles.shot}>
      <img src={useBaseUrl(src)} alt={alt} />
      <figcaption>{caption}</figcaption>
    </figure>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title="Visuals"
      description="Line graphs, matrices, bar plots and diagrams for technical blog posts in the CV palette.">
      <main>
        <section className={styles.hero}>
          <div className="container">
            <div className={styles.heroGrid}>
              <div className={styles.heroHead}>
                <div className={styles.kicker}>lab / visuals</div>
                <Heading as="h1" className={styles.heroTitle}>
                  Beautiful figures for technical writing
                </Heading>
              </div>
              <div className={styles.heroVisual}>
                <img
                  className={styles.heroLogo}
                  src={useBaseUrl('/img/logo.svg')}
                  alt="Visuals logo: 3D bars"
                  width="512"
                  height="512"
                />
              </div>
              <div className={styles.heroBody}>
                <p className={styles.heroLead}>
                  <code>visuals</code> renders line graphs, distributions, matrices, heatmaps,
                  bar plots, 3D surfaces, contour plots, diagrams and tables from Python. Dark CV
                  palette, JetBrains Mono, HTML/SVG through headless Chromium, no Python plotting
                  dependencies.
                </p>
                <div className={styles.buttons}>
                  <Link className={clsx('button button--primary button--lg', styles.primary)} to="/docs/intro">
                    Read the docs
                  </Link>
                  <Link className={clsx('button button--outline button--lg', styles.secondary)} to="/docs/quickstart">
                    Quick start
                  </Link>
                  <Link
                    className={clsx('button button--outline button--lg', styles.secondary)}
                    href={siteConfig.customFields.repoUrl}>
                    {siteConfig.customFields.repoLabel} repo
                  </Link>
                </div>
                <div className={styles.palette} aria-label="Palette colours">
                  <span><i style={{background: '#3d3d3d'}} />#3d3d3d</span>
                  <span><i style={{background: '#47474e'}} />#47474e</span>
                  <span><i style={{background: '#ccc0fc'}} />#ccc0fc</span>
                  <span><i style={{background: '#f3f3f3'}} />#f3f3f3</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="container">
          <div className={styles.gallery}>
            <Shot
              src="/img/linegraph-example.png"
              alt="Line graph with confidence band and observations"
              caption="Line graph with confidence band and scatter points"
            />
            <Shot
              src="/img/matrix-example.png"
              alt="Heatmap matrix example"
              caption="Heatmap matrix with row and column labels"
            />
            <Shot
              src="/img/dashboard-example.png"
              alt="Dashboard combining a heatmap, bar chart and table"
              caption="Composition: panels, bar chart, heatmap and table"
            />
          </div>
        </section>

        <section className={clsx('container', styles.section)}>
          <div className={styles.sectionHead}>
            <div className={styles.kicker}>What is inside</div>
            <Heading as="h2">One small library, consistent figures</Heading>
          </div>
          <div className={styles.cards}>
            {features.map((feature) => (
              <Feature key={feature.title} {...feature} />
            ))}
          </div>
        </section>

        <section className={clsx('container', styles.section)}>
          <div className={styles.split}>
            <div>
              <div className={styles.kicker}>Install and run</div>
              <Heading as="h2">From checkout to PNG in one command</Heading>
              <p className={styles.muted}>
                The installer puts a small <code>visuals</code> wrapper in{' '}
                <code>~/.local/bin</code>. Copy the examples, run a script and open the
                rendered PNG.
              </p>
            </div>
            <pre className={styles.snippet}><code>{`cd ~/projects/visuals
./install.sh

visuals examples ~/my-visuals
cd ~/my-visuals
visuals run linegraph.py`}</code></pre>
          </div>
        </section>
      </main>
    </Layout>
  );
}
