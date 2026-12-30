import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

export default function RepoLink() {
  const {siteConfig} = useDocusaurusContext();
  return <a href={siteConfig.customFields.repoUrl}>{siteConfig.customFields.repoUrl}</a>;
}
