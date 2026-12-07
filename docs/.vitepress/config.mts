import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

const base =
  process.env.VITEPRESS_BASE ||
  (process.env.DEPLOY_PAGES === 'true' ? '/wyze-photogrammetry-scanner/' : '/')

export default withMermaid(
  defineConfig({
    title: 'WyzeScan 3D',
    description:
      'Open-source multi-camera Wyze Cam v2 & Cam Pan 3D photogrammetry scanner with parametric build123d CAD, Thingino firmware provisioning, ChArUco metric calibration, and CUDA COLMAP/Nerfstudio reconstruction.',
    base,
    appearance: 'dark',
    srcExclude: ['superpowers/**', 'full-assembly-bom-plan.md'],
    ignoreDeadLinks: [
      /\/downloads\//,
      /\.\.\/cad\//
    ],
    head: [
      ['link', { rel: 'icon', type: 'image/svg+xml', href: `${base}icon.svg` }]
    ],
    themeConfig: {
      logo: '/icon.svg',
      siteTitle: 'WyzeScan 3D',
      outline: {
        level: [2, 3],
        label: 'On this page'
      },
      search: {
        provider: 'local'
      },
      nav: [
        { text: 'Home', link: '/' },
        { text: 'Hardware & Assembly', link: '/hardware' },
        { text: 'Software & CUDA', link: '/software' },
        { text: 'Bill of Materials', link: '/bom' },
        { text: 'Architecture', link: '/architecture' },
        { text: 'Downloads', link: '/downloads' }
      ],
      sidebar: [
        {
          text: 'Overview & Downloads',
          collapsed: false,
          items: [
            { text: 'Project Showcase', link: '/' },
            { text: 'STLs, STEPs & ChArUco', link: '/downloads' }
          ]
        },
        {
          text: 'Build & Hardware',
          collapsed: false,
          items: [
            { text: 'Bill of Materials', link: '/bom' },
            { text: 'Printing & Assembly Guide', link: '/hardware' }
          ]
        },
        {
          text: 'Software & Engineering',
          collapsed: false,
          items: [
            { text: 'Thingino, CLI & CUDA Pipeline', link: '/software' },
            { text: 'System Architecture', link: '/architecture' }
          ]
        }
      ],
      socialLinks: [
        { icon: 'github', link: 'https://github.com/spelech/wyze-photogrammetry-scanner' }
      ],
      footer: {
        message: 'Open-Source Parametric CAD & CUDA Photogrammetry · Zero-Support MK3.5S Print Manifest',
        copyright: 'MIT License · Steven T. Pelech'
      }
    },
    mermaid: {
      theme: 'dark',
      htmlLabels: false,
      flowchart: {
        htmlLabels: false,
        padding: 20,
        nodeSpacing: 44,
        rankSpacing: 52,
        useMaxWidth: true
      },
      themeVariables: {
        fontSize: '13px',
        fontFamily: 'ui-sans-serif, system-ui, -apple-system, sans-serif'
      }
    }
  })
)
