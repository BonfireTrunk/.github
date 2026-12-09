BUN_REPOSITORY = "oven-sh/bun"


def requested_bun_version(path):
    """The exact version the file names, or None for the latest stable release."""
    file = Path(path)
    require(file.name in {"package.json", ".bun-version"}, "bun-version-file must be a package.json or a .bun-version file")
    if not file.is_file():
        print(f"::warning::{path} does not exist; installing the latest stable Bun")
        return None
    if file.name == "package.json":
        package = json.loads(file.read_text())
        require(isinstance(package, dict), f"{path} must hold a JSON object")
        manager = package.get("packageManager") or ""
        require(isinstance(manager, str), f"{path} packageManager must be a string")
        value = manager.partition("+")[0].removeprefix("bun@") if manager.startswith("bun@") else ""
    else:
        value = file.read_text().strip()
        if value == "latest":
            return None
    if not value:
        print(f"::warning::{path} names no Bun version; installing the latest stable Bun")
        return None
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value),
            f"{path} must name an exact Bun version such as 1.2.3: {value}")
    return value


def latest_bun_version():
    # GitHub's latest release is the newest one that is neither a draft nor a prerelease.
    tag = request("https://api.github.com/repos/" + BUN_REPOSITORY + "/releases/latest", token=os.environ.get("GH_TOKEN"))["tag_name"]
    match = re.fullmatch(r"bun-v([0-9]+\.[0-9]+\.[0-9]+)", tag)
    require(match is not None, "Unexpected latest Bun release tag: " + tag)
    return match[1]


def bun_asset():
    machine = os.uname()
    require(machine.sysname == "Linux" and machine.machine == "x86_64", "Bun is installed only on Linux x64 runners")
    # Bun's own installer picks the baseline build for CPUs without AVX2.
    avx2 = "avx2" in Path("/proc/cpuinfo").read_text().split()
    return "bun-linux-x64" if avx2 else "bun-linux-x64-baseline"


def install_bun():
    bun_version = requested_bun_version(os.environ["BUN_VERSION_FILE"]) or latest_bun_version()
    asset = bun_asset()
    archive_name = asset + ".zip"
    downloads = Path(os.environ["RUNNER_TEMP"]) / "bun-download"
    downloads.mkdir()
    subprocess.run(["gh", "release", "download", "bun-v" + bun_version, "--repo", BUN_REPOSITORY,
                    "--pattern", archive_name, "--pattern", "SHASUMS256.txt", "--dir", str(downloads)], check=True)
    sums = [line.split() for line in (downloads / "SHASUMS256.txt").read_text().splitlines()]
    expected = [parts[0] for parts in sums if len(parts) == 2 and parts[1] == archive_name]
    actual = digest(downloads / archive_name)
    require(len(expected) == 1 and expected[0] == actual,
            f"{archive_name} for Bun {bun_version} does not match the SHA-256 in its SHASUMS256.txt")
    with zipfile.ZipFile(downloads / archive_name) as archive:
        member = asset + "/bun"
        require(member in archive.namelist(), f"{archive_name} has no {member}")
        content = archive.read(member)
    bin_directory = Path(os.environ["RUNNER_TEMP"]) / "bun" / "bin"
    bin_directory.mkdir(parents=True)
    executable = bin_directory / "bun"
    executable.write_bytes(content)
    executable.chmod(0o755)
    (bin_directory / "bunx").symlink_to("bun")
    without_token = {key: value for key, value in os.environ.items() if key != "GH_TOKEN"}
    require(run(str(executable), "--version", env=without_token) == bun_version,
            "The installed Bun reports a version other than " + bun_version)
    with open(os.environ["GITHUB_PATH"], "a") as stream:
        stream.write(str(bin_directory) + "\n")
    print(f"Installed Bun {bun_version} from {archive_name}, SHA-256 {actual}")


if __name__ == "__main__":
    install_bun()
