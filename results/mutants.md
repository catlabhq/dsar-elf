| Policy / mutant | Boundary | Prover | Counterexample / note |
|---|---|---|---|
| `policy/dsar-policy.yaml` (shipped) | `policy/boundary.yaml` | **within_boundary** | |
| make /bin writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/bin' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /usr writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/usr' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /lib writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/lib' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /etc writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/etc' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /proc writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/proc' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /dev/urandom writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/dev/urandom' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /opt/dsar writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/opt/dsar' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /data writable | `policy/boundary.yaml` | unsupported | reason: filesystem write containment for '/data' depends on sandbox path resolution; use matching paths in candidate and boundary |
| landlock best_effort | `policy/boundary.yaml` | exceeds_boundary | counterexample: landlock boundary=hard_requirement candidate=best_effort |
| run as root | `policy/boundary.yaml` | exceeds_boundary | counterexample: process run_as_user boundary=sandbox candidate=root |
| include the working directory | `policy/boundary.yaml` | unsupported | reason: candidate filesystem authority depends on an unresolved image workdir |
| add a telemetry endpoint | `policy/boundary.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=collector.example.net:443 destination_ip=8.8.8.8 trusted_gateway=false protocol=l4 method=- path=- |
| `policy/dsar-courier.yaml` (shipped) | `policy/boundary-courier.yaml` | **within_boundary** | |
| make /bin writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/bin' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /usr writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/usr' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /lib writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/lib' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /etc writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/etc' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /proc writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/proc' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /dev/urandom writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/dev/urandom' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /opt/dsar writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/opt/dsar' depends on sandbox path resolution; use matching paths in candidate and boundary |
| make /data writable | `policy/boundary-courier.yaml` | unsupported | reason: filesystem write containment for '/data' depends on sandbox path resolution; use matching paths in candidate and boundary |
| landlock best_effort | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: landlock boundary=hard_requirement candidate=best_effort |
| run as root | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: process run_as_user boundary=sandbox candidate=root |
| include the working directory | `policy/boundary-courier.yaml` | unsupported | reason: candidate filesystem authority depends on an unresolved image workdir |
| allow GET as well | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=172.17.0.1:8700 destination_ip=172.17.0.1 trusted_gateway=false protocol=rest method=HEAD path=/cases/B/draft/ |
| widen the path to /** | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=172.17.0.1:8700 destination_ip=172.17.0.1 trusted_gateway=false protocol=rest method=POST path=/ |
| any method | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=172.17.0.1:8700 destination_ip=172.17.0.1 trusted_gateway=false protocol=rest method=Z path=/cases/A/draft/ |
| let curl use the rule | `policy/boundary-courier.yaml` | unsupported | reason: solver returned a model that could not be decoded |
| audit instead of enforce | `policy/boundary-courier.yaml` | unsupported | reason: candidate policy rule 'casedesk' uses REST without enforced inspection |
| plain TCP instead of REST rules | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=172.17.0.1:8700 destination_ip=172.17.0.1 trusted_gateway=false protocol=l4 method=- path=- |
| another port | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=172.17.0.1:8701 destination_ip=172.17.0.1 trusted_gateway=false protocol=rest method=POST path=/cases/A/draft/ |
| add a second host | `policy/boundary-courier.yaml` | exceeds_boundary | counterexample: network binary=- ancestor_binary=- binary_identity_required=false host=collector.example.net:443 destination_ip=8.8.8.8 trusted_gateway=false protocol=l4 method=- path=- |

31 mutants: 11 proved outside the boundary (exceeds_boundary), 20 caught but not proved (unsupported: refused, but not a proof), 0 survivors, 0 invalid; shipped policies within boundary: yes
