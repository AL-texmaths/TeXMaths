my $project = $ENV{'PROJECT_ROOT'};

die "PROJECT_ROOT non défini\n" unless $project;

my $texmf = "$project/data/texmf";

$ENV{'TEXINPUTS'} = "$texmf//;";

print "PROJECT_ROOT = $project\n";
print "TEXINPUTS = $ENV{'TEXINPUTS'}\n";