import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

export default function DeployDocs() {
  const {siteConfig} = useDocusaurusContext();
  const {repoLabel, docsUrl} = siteConfig.customFields;

  if (repoLabel === 'GitHub') {
    return (
      <>
        <p>
          Pushing to <code>main</code> runs GitHub Actions, which builds <code>website/</code> and
          deploys it to GitHub Pages at <a href={docsUrl}>{docsUrl}</a>.
        </p>
        <p>
          For a local preview, run <code>npm start</code>; <code>npm run build</code> writes the
          production site to <code>website/build</code>.
        </p>
      </>
    );
  }

  return (
    <>
      <p>
        <code>./scripts/publish-pages</code> builds the site and pushes <code>website/build</code>{' '}
        as a single orphan commit on <code>pages</code>, which Gitea Pages serves at{' '}
        <a href={docsUrl}>{docsUrl}</a> behind the Pocket ID login gate:
      </p>
      <pre>
        <code>{'./scripts/publish-pages\n# or\nmake publish'}</code>
      </pre>
    </>
  );
}
