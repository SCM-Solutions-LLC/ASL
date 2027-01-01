// The follow card alone, on a clear background, laid over the last shot.
import { Composition, registerRoot } from "remotion";
import "../../src/fonts";
import { FollowCard } from "../../src/brand/ui";

const Card = () => <FollowCard from={0} />;
registerRoot(() => <Composition id="card" component={Card} width={1080} height={1920} fps={30} durationInFrames={75} />);
