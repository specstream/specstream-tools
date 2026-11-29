# frozen_string_literal: true

# Install with:
#   brew tap specstream/specstream-tools https://github.com/specstream/specstream-tools
#   brew install specstream
#
# The url and sha256 are the wheel on PyPI. After each release they are updated from
# https://pypi.org/pypi/specstream-client/<version>/json.
class Specstream < Formula
  desc "Command-line client for SpecStream, the live web data engine"
  homepage "https://specstream.ai"
  url "https://files.pythonhosted.org/packages/60/4d/da5bd4c8d5a04fb72cb5eec651fad64f114d1ac3abe738af5a0f4763ede1/specstream_client-1.5.2-py3-none-any.whl", using: :nounzip
  version "1.5.2"
  sha256 "da3451015bca46eda0bc46b5518690e25e459c59ac0d4d1bf300bb56b50d132c"
  license "MIT"

  depends_on "python@3.12"

  def install
    python = formula_opt_libexec("python@3.12")/"bin/python"
    venv = libexec/"venv"
    system python, "-m", "venv", venv
    system venv/"bin/pip", "install", "--no-cache-dir", buildpath/"specstream_client-#{version}-py3-none-any.whl"
    bin.install_symlink venv/"bin/specstream"
  end

  test do
    help = shell_output("#{bin}/specstream --help")
    assert_match "compile", help
    assert_match "quote-capacity-work", help
    assert_match "authorize-capacity-work", help
    assert_match "get-capacity-balance", help
    assert_match "scholarly_work", shell_output("#{bin}/specstream families")
  end
end
