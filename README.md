# IAM website 

## Development prerequisites

The website is built using Hugo Extended and the Docsy theme,
managed through Hugo Modules.

The following versions are used by the CI workflow:

- Hugo Extended 0.165.0
- Go 1.27
- Node.js 24

## Running the website locally

Clone the repository:

```bash
git clone https://github.com/indigo-iam/iam-website.git
cd iam-website
```

Install the JavaScript dependencies:

```bash
npm ci
```

Start the Hugo development server:

```bash
hugo server -D -F
```

The website will be available at http://localhost:1313/.

## Building the website

To reproduce the production build locally, run:

```bash
HUGO_ENV=production hugo --gc -F
```
